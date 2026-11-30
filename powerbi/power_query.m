// Stage 11 - Power Query (M). In Power BI Desktop: Home > Transform data > New Source > Blank Query > Advanced Editor.
// 1) Create a text parameter  BasePath  = the folder of the repository, e.g.  C:\projects\berka_project\data\clean\
// 2) Create one query per table with the pattern below (change the file name and the column types).

// ---------- loans ----------
let
    Source   = Csv.Document(File.Contents(BasePath & "loans.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed    = Table.TransformColumnTypes(Promoted, {
                 {"loan_id", Int64.Type}, {"account_id", Int64.Type}, {"client_id", Int64.Type}, {"loan_date", type date},
                 {"amount", Int64.Type}, {"duration", Int64.Type}, {"payments", type number}, {"status", type text},
                 {"status_label", type text}, {"bad_loan", Int64.Type}}, "en-US"),
    NoDupes  = Table.Distinct(Typed, {"loan_id"}),
    AmountBand = Table.AddColumn(NoDupes, "amount_band", each
                   if [amount] <= 66732 then "Q1 (<= 66.7k)" else if [amount] <= 116928 then "Q2 (66.7k-116.9k)"
                   else if [amount] <= 210654 then "Q3 (116.9k-210.7k)" else "Q4 (> 210.7k)", type text)
in
    AmountBand

// ---------- clients ----------   (same pattern)
// let Source = Csv.Document(File.Contents(BasePath & "clients.csv"), [Delimiter=",", Encoding=65001]),
//     Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
//     Typed = Table.TransformColumnTypes(Promoted, {{"client_id", Int64.Type}, {"birth_date", type date}, {"gender", type text},
//             {"district_id", Int64.Type}, {"district_name", type text}, {"region", type text}, {"avg_salary", Int64.Type}, {"account_id", Int64.Type}}, "en-US")
// in Typed

// ---------- transactions ---------- (same pattern; trans_date as date, amount and balance as number, keep type_en / operation_en / k_symbol_en)
// ---------- Excel source (alternative): Excel.Workbook(File.Contents("...\excel\berka_excel_project.xlsx"), true, true){[Item="loans", Kind="Sheet"]}[Data]
