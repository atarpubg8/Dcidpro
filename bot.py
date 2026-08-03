from flask import Flask, request, jsonify

app = Flask(__name__)

# Veri dosyasının yolu
DATA_FILE = 'dcid.txt'

def veriyi_oku_ve_parse_et():
    """dcid.txt dosyasını okur ve sözlük (dictionary) haline getirir."""
    veri_sozlugu = {}
    try:
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            satirlar = f.readlines()
        
        mevcut_kayit = {}
        for satir in satirlar:
            satir = satir.strip()
            if satir.startswith("DİSCORD ID:"):
                mevcut_kayit['discord_id'] = satir.replace("DİSCORD ID:", "").strip()
            elif satir.startswith("EPOSTA:"):
                mevcut_kayit['email'] = satir.replace("EPOSTA:", "").strip()
            elif satir.startswith("TARİH:"):
                mevcut_kayit['tarih'] = satir.replace("TARİH:", "").strip()
            elif satir.startswith("------------------------------"):
                # Kayıt tamamlandı, sözlüğe ekle
                if mevcut_kayit.get('discord_id') and mevcut_kayit.get('email'):
                    # Hem ID ile hem de Email ile arayabilmek için iki anahtar ekliyoruz
                    veri_sozlugu[mevcut_kayit['discord_id']] = mevcut_kayit.copy()
                    veri_sozlugu[mevcut_kayit['email']] = mevcut_kayit.copy()
                mevcut_kayit = {} # Sıradaki kayıt için temizle
                
    except FileNotFoundError:
        print("Hata: dcid.txt dosyası bulunamadı!")
    return veri_sozlugu

@app.route('/')
def ana_sayfa():
    return 'API Çalışıyor! Kullanım: /ara?q=ID_veya_EPOSTA'

@app.route('/ara', methods=['GET'])
def bilgi_getir():
    # Kullanıcının girdiği değeri al (örn: /ara?q=945985471727)
    sorgu = request.args.get('q')
    
    if not sorgu:
        return jsonify({"hata": "Lütfen bir Discord ID veya E-posta giriniz. Örn: /ara?q=945985471727"}), 400

    # Verileri hafızaya yükle (Her istekte okumak yerine böyle yaptık)
    veritabani = veriyi_oku_ve_parse_et()
    
    # Veriyi bul
    sonuc = veritabani.get(sorgu.strip())

    if sonuc:
        return jsonify(sonuc)
    else:
        return jsonify({"hata": "Veri tabanında böyle bir kayıt bulunamadı"}), 404

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
