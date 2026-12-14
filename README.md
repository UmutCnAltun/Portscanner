PortScanner

Python ile yazılmış, çoklu iş parçacıklı (multithreaded) TCP port tarayıcı. Harici kütüphane gerektirmez, yalnızca standart kütüphane kullanır.

 Yasal uyarı: Bu araç eğitim amaçlıdır. Yalnızca kendi sistemlerinizde veya yazılı izin aldığınız sistemlerde kullanın. İzinsiz tarama yasa dışı olabilir. Geliştirici kötüye kullanımdan sorumlu değildir.

Özellikler

* Port aralığı, tekil port veya liste ile tarama (1-1024, 22,80,443)
* En yaygın portlar için hızlı mod (--top)
* ThreadPoolExecutor ile paralel tarama
* Servis adı tespiti
* Banner grabbing (servis sürüm bilgisi okuma)
* Sonuçları JSON olarak dışa aktarma
* Alan adı çözümleme ve hata yönetimi

Gereksinimler

* Python 3.10+

Kullanım

# Yerel makinede ilk 1024 portu tara
python portscanner.py 127.0.0.1

# Belirli portlar
python portscanner.py 127.0.0.1 -p 22,80,443,3306

# Port aralığı + banner bilgisi
python portscanner.py 127.0.0.1 -p 1-10000 -b

# En yaygın portlar, sonucu JSON'a kaydet
python portscanner.py scanme.nmap.org --top -o sonuc.json

Parametre	Açıklama	Varsayılan
target	IP veya alan adı	zorunlu
-p, --ports	Taranacak portlar	1-1024
--top	Yaygın portları tara	kapalı
-t, --threads	İş parçacığı sayısı	100
--timeout	Zaman aşımı (sn)	1.0
-b, --banner	Banner oku	kapalı
-o, --output	JSON çıktı dosyası	yok

Örnek Çıktı

Hedef: 127.0.0.1 (127.0.0.1) | 1024 port taranıyor...

PORT    SERVİS         BANNER
--------------------------------------------------
80      http           HTTP/1.0 200 OK
443     https

2 açık port bulundu. Süre: 1.84 sn

Buraya kendi çalıştırdığın taramanın ekran görüntüsünü ekle.

Nasıl Çalışır?

1. Hedef alan adı IP'ye çözümlenir.
2. Her port için TCP bağlantısı denenir (connect_ex). Bağlantı kurulursa port açıktır.
3. Taramalar bir iş parçacığı havuzunda paralel çalışır.
4. Açık portlarda servis adı bulunur, istenirse banner okunur.
5. Sonuçlar tablo olarak yazdırılır ve istenirse JSON'a kaydedilir.

Test için güvenli hedefler

* 127.0.0.1 (kendi bilgisayarın)
* scanme.nmap.org (Nmap projesinin taramaya izin verdiği test sunucusu)
* Kendi sanal makine lab'ın (VirtualBox, Metasploitable vb.)

Geliştirme fikirleri

UDP tarama desteği
CIDR ile birden fazla IP tarama
CSV / HTML rapor çıktısı
SYN tarama (Scapy ile)