from flask import Flask, request, jsonify

app = Flask(__name__)

DATA_FILE = 'dcid.txt'

def veriyi_oku_ve_parse_et():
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
                if mevcut_kayit.get('discord_id') and mevcut_kayit.get('email'):
                    veri_sozlugu[mevcut_kayit['discord_id']] = mevcut_kayit.copy()
                    veri_sozlugu[mevcut_kayit['email']] = mevcut_kayit.copy()
                mevcut_kayit = {}
    except FileNotFoundError:
        print("Hata: dcid.txt dosyası bulunamadı!")
    return veri_sozlugu

@app.route('/')
def ana_sayfa():
    return 'API Çalışıyor! Kullanım: /ara?q=ID_veya_EPOSTA'

@app.route('/ara', methods=['GET'])
def bilgi_getir():
    sorgu = request.args.get('q')
    if not sorgu:
        return jsonify({"hata": "Lütfen bir Discord ID veya E-posta giriniz. Örn: /ara?q=945985471727"}), 400
    
    veritabani = veriyi_oku_ve_parse_et()
    sonuc = veritabani.get(sorgu.strip())

    if sonuc:
        return jsonify(sonuc)
    else:
        return jsonify({"hata": "Veri tabanında böyle bir kayıt bulunamadı"}), 404

# Bu satır GUNICORN ile çalışırken gerekli değildir ama olsun
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
