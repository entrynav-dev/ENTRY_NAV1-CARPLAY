# oguzkarcan/EntryNav2-CarPlay #15: Feature inquiry: wired CarPlay for first-generation HU_ENTRYNAV (Magneti Marelli EN2/MED)

- State: closed
- Created: 2026-12-16T11:13:40Z
- Author: hmzdml
- URL: https://github.com/oguzkarcan/EntryNav2-CarPlay/issues/15

## Body

Merhaba Oğuz Bey, projeniz için teşekkür ederim. İlk nesil HU_ENTRYNAV için (EntryNav2/EntryEVO değil) kablolu CarPlay portunun fizibilitesi hakkında görüşünüzü almak isterim.

Ünite: 2014 BMW F30, sonradan takılmış orijinal Magneti Marelli EN2/MED, BMW PN 65126821151, Marelli PN 503551691805, HW 004.003.003, FCC RX2EN2, MV/TV 130.006.007, Basic Media (navigasyon menüsü yok). Orijinal ekran korunuyor.

FCC teknik belge: https://fccid.io/m/9f4f94e9196ea80229d33ede904fec45493c609d7cd897c88cb2ddf79da79a9d.pdf . Platformda Cortex-A9, USB, H.264 ve Apple doğrulama donanımı tasarımı belirtiliyor; fiziksel MED varyantındaki MFi desteği doğrulanmadı. Wi-Fi kaldırılmış. UPD07044 paketini salt okunur inceledik, imzalı SWIP/FIS kayıtları mevcut. EntryNav2 paketinizi bu cihazda denemedik.

- İlk nesil EntryNav için port/fizibilite çalışmanız oldu mu?
- ENET ile güvenli salt okunur teşhiste hangi OS/ABI/donanım bilgilerini toplamamız yararlı olur?
- Mevcut kaynak kodun USB, HMI, görüntü ve ses bağımlılıkları açısından bu platforma uyarlanması mümkün görünüyor mu?
- Güvenli test ve geri dönüş yöntemi bulunursa iş birliği/katkı mümkün mü?

Öncelik güvenli ve geri alınabilir kurulum. Farklı platform kapsam dışındaysa anlayışla karşılarım. Teşekkürler.

## Comment by Carstylebmw (2026-12-16T18:11:58Z)
URL: https://github.com/oguzkarcan/EntryNav2-CarPlay/issues/15#issuecomment-7780924029

I also want

## Comment by hmzdml (2026-12-16T18:31:31Z)
URL: https://github.com/oguzkarcan/EntryNav2-CarPlay/issues/15#issuecomment-7781461941

### Open invitation: AI-assisted research for EntryNav1 wired CarPlay
*(Açık çağrı: EntryNav1 kablolu CarPlay için yapay zekâ destekli araştırma)*

If you own an older BMW/MINI with HU_ENTRYNAV (EntryNav1, Magneti Marelli EN1/EN2), or use AI coding/research tools such as ChatGPT, Claude, Gemini or GitHub Copilot, you are welcome to contribute reproducible technical findings to this discussion. Combining our research may help identify a feasible wired Apple CarPlay port without replacing the original display or head unit.

*(Eski BMW/MINI aracınızda HU_ENTRYNAV (EntryNav1, Magneti Marelli EN1/EN2) varsa veya ChatGPT, Claude, Gemini, GitHub Copilot gibi yapay zekâ araçları kullanıyorsanız, doğrulanabilir teknik bulgularınızla bu tartışmaya katkıda bulunabilirsiniz. Araştırmalarımızı birleştirerek orijinal ekranı ve teybi değiştirmeden kablolu Apple CarPlay geliştirme ihtimalini değerlendirebiliriz.)*

Useful starting point / *(Faydalı başlangıç noktası)*: BMW F30, Magneti Marelli EN2/MED, PN 65126821151, FCC RX2EN2, MV/TV 130.006.007. First-generation EntryNav is NOT EntryNav2. Open questions include OS/ABI compatibility, USB/iAP2 and actual MFi hardware support, H.264 rendering, iDrive input, audio integration, and a documented, reversible installation/test method. Reference: https://fccid.io/m/9f4f94e9196ea80229d33ede904fec45493c609d7cd897c88cb2ddf79da79a9d.pdf

*(İlk nesil EntryNav, EntryNav2 değildir. İşletim sistemi/ABI uyumluluğu, USB/iAP2 ve gerçek MFi donanım desteği, H.264 görüntüleme, iDrive kumandası, ses entegrasyonu ve geri alınabilir, belgelenmiş kurulum/test yöntemi araştırılabilir.)*

Please share sources, reproducible observations and small independently testable contributions; clearly distinguish AI-generated hypotheses from verified results. Do not post VINs, credentials or other private data, or flash unverified firmware. This is a voluntary collaboration invitation, not a request that the maintainer commit to supporting another platform. Thank you!

*(Lütfen kaynakları, tekrarlanabilir gözlemleri ve bağımsız test edilebilir küçük katkıları paylaşın; yapay zekâ tahminlerini doğrulanmış sonuçlardan ayırın. Şasi numarası, erişim bilgileri veya özel verileri paylaşmayın ve doğrulanmamış firmware yüklemeyin. Bu gönüllü bir iş birliği çağrısıdır; proje sahibine başka bir platformu destekleme yükümlülüğü getirmez. Teşekkürler!)*

## Comment by oguzkarcan (2026-12-16T20:07:52Z)
URL: https://github.com/oguzkarcan/EntryNav2-CarPlay/issues/15#issuecomment-7784135286

Thanks for the detailed inquiry and polite approach.

This project is built specifically for the Alpine **HU_ENTRYNAV2 (EntryEvo)** platform and relies heavily on its specific architecture (Linux kernel, Wayland compositor, vMOST audio routing, and Alpine HMI/RHMI plugin stack). First-generation **HU_ENTRYNAV (EntryNav1 / Magneti Marelli)** uses completely different hardware, OS, and HMI internals, so a port is not feasible and is out of scope for this repository.

Closing this as out of scope / not planned.
