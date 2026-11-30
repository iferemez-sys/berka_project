# Mənim son yoxlama siyahım (tick each box)

## A. R (Stage 9-10) - RStudio
- [ ] RStudio-da `File > New Project > Existing Directory` -> bu qovluğu seçin (working directory = repo root)
- [ ] Console: `install.packages(c("dplyr","ggplot2","plotly","htmlwidgets"))` (bir dəfə)
- [ ] `source("r/stage9_descriptive.R")` -> sonda yazılmalıdır: `Max absolute difference R vs Python: 0` (və ya 0.01-dən kiçik)
- [ ] `source("r/stage10_visualisation.R")` -> `docs/figures/` içində 2 PNG + 1 HTML yaranmalıdır
- [ ] Xəta çıxsa: mesajı Claude-a yapışdırın

## B. Power BI (Stage 11-12) - powerbi/POWERBI_GUIDE.md
- [ ] 3 CSV import (data/clean), Power Query M kodu, relationships
- [ ] DAX: Bad Loan %, Portfolio, Avg Balance  -> yoxlama: 11.1 %, 103,261,740, 41,286 vs 35,175
- [ ] Dashboard: KPI kartları, slicer-lər, 3 qrafik, matrix
- [ ] Tableau Public və ya Looker Studio-da eyni səhifə + müqayisə cədvəlini doldurun
- [ ] Screenshot-ları `powerbi/` qovluğuna qoyun

## C. Google Sheets (Stage 1)
1. sheets.google.com -> Blank -> File > Import > Upload -> `excel/berka_excel_project.xlsx` -> "Insert new sheet(s)"
2. Formulalar işləməlidir (tarix, DATEDIF, PMT). Əgər `#REF!` çıxsa, `Parameters` vərəqinin də import olunduğunu yoxlayın
3. Share > General access: "Anyone with the link" + **Commenter** (və ya müəllimin e-poçtunu Viewer/Commenter əlavə edin)
4. Linki README.md-nin başına yazın

## D. data/original
- [ ] `ff_data_analitcs.xlsx` faylını `data/original/` qovluğuna kopyalayın (toxunmayın). Fayl böyükdür: `.gitignore` onu GitHub-a göndərmir; README-də Kaggle linkini saxlayın

## E. GitHub
```bash
cd berka_project
git init
git add .
git commit -m "Berka bank project: stages 0-14"
git branch -M main
git remote add origin https://github.com/<istifadəçi>/berka_project.git
git push -u origin main
```
(GitHub-da əvvəlcə boş repo yaradın: New repository, README əlavə etməyin.)
Colab üçün: `notebooks/berka_colab.ipynb` -> GitHub-dan açın, birinci hüceyrədəki `git clone` sətrindəki `#` işarələrini silib URL-i yazın.

## F. Reflection (docs/stage14_report.md sonu) - öz sözlərinizlə 3-4 cümlə
Suallar: 1) Ən çətin addım hansı idi və niyə? 2) Hansı alət sizi təəccübləndirdi (məsələn, Excel-in rəqəmləri tarixə çevirməsi)? 3) Datadakı hansı problem nəticəni dəyişə bilərdi (1998 kreditləri, 0% faiz)? 4) Daha çox vaxtınız olsaydı nəyi fərqli edərdiniz?

## G. Təqdimat
- [ ] `docs/presentation_outline.md` üzrə 8 slayd; qrafiklər `docs/figures/`-dan
- [ ] Peer review: yoldaşınız `README.md`-ni oxuyub anlaşılmayanı qeyd etsin
