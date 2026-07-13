# ABC-XYZ Envanter — ABC bir plan değildir

![Python](https://img.shields.io/badge/python-3.10+-blue) ![License](https://img.shields.io/badge/license-MIT-green)

🇬🇧 English version: [README.md](README.md)

> ABC analizini herkes yapar. Planlama kararları ise çoğu ekibin hiç hesaplamadığı harfte yaşar: **değişkenlik ekseni XYZ.**
> Ders kitabındaki emniyet stoku formülü mü? Stoku her yerde μ + 1,64σ'ya kurun: istikrarlı (X) ürünler **%99,5** dolum oranı verir — oynak (Z) ürünler **%82,7** verir ve çevrim servisi metriği (**%93,4**) hasarı kibarca gizler.

Değer, paranın nerede olduğunu söyler. Değişkenlik, doğru aracın tahmin mi, tampon mu, yoksa yeniden yapılandırma mı olduğunu söyler. Bu proje bir portföyü iki eksende sınıflandırır, standart emniyet stoku formülünü her sınıfta strese sokar ve aynısını sizin verinizde yapan — her hücre için politika önerisi veren — bir Streamlit planlayıcısıyla gelir.

## İki eksen

![ABC-XYZ dağılımı](charts/abc_xyz_scatter.svg)

Klasik Pareto işin kolay yarısı — bu portföyde 15 SKU (%31) değerin %80'ini taşıyor:

![Pareto eğrisi](charts/pareto_curve.svg)

## 9-kutu ve her hücrede ne yapmalı

| | **X** (CV < 0,5) | **Y** (0,5 ≤ CV < 1,0) | **Z** (CV ≥ 1,0) |
|---|---|---|---|
| **A** | 14 SKU · değerin %76,5'i — *sıkı tahmin, otomasyon, düşük tampon* | 1 · %3,2 — *tahmin + sağlıklı tampon* | 0 · %0 — *var olduğunda: tahmin kovalama; tampon kur ya da siparişe üret* |
| **B** | 9 · %13,6 — *min-maks kuralları, az ilgi* | 0 · %0 | 2 · %1,7 — *tampon ya da daha uzun vaat tarihleri* |
| **C** | 3 · %1,0 — *tam otomatik pilot* | 4 · %0,8 — *basit kurallar* | 15 · %3,2 — *rasyonalizasyon: bitir, birleştir, talebe bağla* |

İki dürüst not: bu sentetik portföyün A-Z hücresi boş — gerçek portföyler nadiren bu kadar naziktir ve planlama kariyerleri A-Z'de yapılır. C-Z köşesi (15 SKU, değerin %3,2'si) ise planlamacı saatlerinin ölmeye gittiği yerdir: oradaki doğru politika daha iyi tahmin değil, *daha az* yönetimdir.

## Emniyet stoku formülü, stres testinde

Standart formül (SS = z·σ·√LT) talebin kabaca normal dağıldığını varsayar. Oynak SKU'larda öyle değildir — bu yüzden her SKU'nun stokunu "%95" seviyesine kurdum ve o politikanın 36 ayda gerçekte ne teslim edeceğini ölçtüm:

![Servis vaadi ve teslimi](charts/service_promise_vs_delivery.svg)

Çevrim servisi (stoksuz ay oranı) Z ürünlerde bile hedefe *yakın görünür* — çünkü sıfır talepli aylar bedavadan geçer. **Dolum oranı** — gerçekten karşılanan birim payı — doğruyu söyler: oynak sınıfta %82,7. Sözleşmeleriniz dolum oranı konuşuyor, formülünüz çevrim servisi hesaplıyorsa, bu fark keşfedilmeyi bekleyen bir ceza maddesidir.

**Servis hedefleri slogan değil, fiyatlama kararıdır.** Her ekstra "dokuz", orantısız daha fazla stoka mal olur:

![Dokuzların maliyeti](charts/cost_of_nines.svg)

## Kendi portföyünüzde çalıştırın

```bash
pip install -r requirements.txt
python generate_data.py     # sentetik veri setini yeniden üretir (seed'li)
python analysis.py          # sınıflandırmayı, stres testini ve grafikleri yeniden hesaplar
streamlit run app.py        # etkileşimli: CSV'nizi yükleyin, 9-kutu + politikalar + SS hesaplayıcı
```

Uygulama aylık satır bekler: `sku, month, qty` (opsiyonel `unit_price` — onsuz ABC hacme göre sıralar). Normal-formül hesaplayıcısını Z-sınıfı bir SKU'da kullandığınızda sizi uyarır — çünkü formülün yanılttığı yer tam orasıdır.

## Veri hakkında

**Tamamen sentetik**, seed'li üreteç dahil — [forecast-accuracy-lab](https://github.com/gulmezeren2-byte/forecast-accuracy-lab) çalışmasındaki 48 SKU'luk portföyün aynısı; iki çalışma birbirini tamamlar: orada tahmin edilmesi en zor çıkan ürünler, burada emniyet stoku formülünün çöktüğü ürünlerdir. Bu tesadüf değildir; aynı değişkenliğe iki kez yanlış araçla saldırılmasıdır.

## Yöntem notları

- **CV eşikleri (0,5 / 1,0) kanun değil, gelenektir.** Segment sınırları portföyünüzün doğal kırılmalarını izlemeli; kod bu yüzden eşikleri açık sabitler olarak tutar.
- **Çevrim servisi ile dolum oranı farklı soruları yanıtlar.** Sözleşmeler genellikle dolum oranını kasteder; panolar genellikle çevrim servisini gösterir. Biri sizin yerinize hizalamadan önce siz hizalayın.
- **9-kutu bir kaynak tahsis haritasıdır.** Çıktısı "bir sınıflandırma" değildir — C-Z'den A-X/A-Z'ye taşınan planlamacı saatleri ve değişkenliğin gerçekten yaşadığı yere taşınan tampon parasıdır.

## Yol haritası

- [ ] Y/Z ürünler için dolum-oranı-hedefli emniyet stoku (base-stock optimizasyonu)
- [ ] Yavaş dönen / ölü stok dedektörü ve rasyonalizasyon kısa listesi
- [ ] Power BI 9-kutu şablonu

## Hakkında

**[Eren Gülmez](https://www.linkedin.com/in/erengulmez)** tarafından tasarlandı ve geliştirildi — endüstri mühendisi, İstanbul. *Ölçüm dürüstlüğü* serimin üçüncü parçası: [otif-analytics](https://github.com/gulmezeren2-byte/otif-analytics) → [forecast-accuracy-lab](https://github.com/gulmezeren2-byte/forecast-accuracy-lab) → bu. Metrikler gerçeği anlatmalı, slaytları süslememeli.

Açık endüstri mühendisliği araç setinin parçası → **[awesome-industrial-engineering](https://github.com/gulmezeren2-byte/awesome-industrial-engineering)**

## Lisans

[MIT](LICENSE)
