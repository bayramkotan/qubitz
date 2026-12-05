"""Interface strings. Every visible text lives here, per language."""
from __future__ import annotations

from . import settings

LANGUAGES = {"tr": "🇹🇷 Türkçe", "en": "🇬🇧 English"}

STRINGS: dict[str, dict[str, str]] = {
    "tr": {
        "app.subtitle": "Kuantum bilgisayarlar nasıl çalışır — dokunarak öğren",
        "nav.title": "Modüller",
        "nav.m1": "1 · Kübit ve Bloch küresi",
        "nav.m2": "2 · Kuantum kapıları",
        "nav.m3": "3 · Ölçüm ve olasılık",
        "nav.m4": "4 · Dolanıklık",
        "nav.m5": "5 · Devre editörü",
        "nav.m6": "6 · Algoritmalar",
        "nav.m7": "7 · Gürültü ve dekoherans",
        "nav.soon": "yakında",
        "lang": "Dil",
        "theme.label": "Tema",
        "theme.klasik": "Klasik",
        "theme.kagit": "Kâğıt",
        "theme.gece": "Gece",
        "theme.kuzey": "Kuzey",
        "theme.kehribar": "Kehribar",
        "theme.lab": "Laboratuvar",
        "theme.gul": "Gül",
        "sphere.hint": "Küreyi farenle sürükleyerek döndür · çift tık: varsayılan görünüm",
        "ctl.gates": "Kapılar",
        "ctl.angles": "Kendin ayarla",
        "ctl.theta": "θ (kutuptan uzaklık)",
        "ctl.phi": "φ (ekvatorda dönüş / faz)",
        "ctl.reset": "↺ |0⟩'a dön",
        "ctl.history": "Uygulananlar:",
        "ctl.history.empty": "henüz kapı uygulanmadı",
        "st.title": "Kübitin durumu",
        "st.prob": "Ölçünce ne çıkar?",
        "st.measure": "🎲 Bir kez ölç",
        "st.sample": "📊 1000 kez ölç",
        "st.result": "Sonuç: {r} — kübit artık |{r}⟩ durumuna çöktü.",
        "st.sample.result": "1000 özdeş kübit hazırlanıp ölçüldü: {z} kez 0, {o} kez 1.",
        "st.sample.empty": "Histogram için “1000 kez ölç”e bas.",
        "les.step": "Adım {i} / {n}",
        "les.prev": "◀ Geri",
        "les.next": "İleri ▶",
        "les.task": "🎯 Görev",
        "les.done": "✅ Harika, görev tamam!",
        "gate.X": "X — “kuantum DEĞİL”. |0⟩ ↔ |1⟩ çevirir. Küreyi x ekseni etrafında 180° döndürür.",
        "gate.Y": "Y — Hem bit hem faz çevirir. y ekseni etrafında 180° dönüş.",
        "gate.Z": "Z — Faz çevirir: |1⟩'in işaretini değiştirir. z ekseni etrafında 180°. Olasılıklar değişmez!",
        "gate.H": "H (Hadamard) — Süperpozisyon kapısı. |0⟩'ı ekvatora, eşit olasılığa (%50/%50) taşır.",
        "gate.S": "S — z ekseni etrafında 90° faz dönüşü.",
        "gate.T": "T — z ekseni etrafında 45° faz dönüşü.",
        # ---- lesson, module 1 ----
        "m1.s1.title": "Klasik bit: 0 ya da 1",
        "m1.s1.body": (
            "<p>Bildiğin bilgisayarlar <b>bit</b> kullanır. Bir bit bir ışık anahtarı gibidir: "
            "ya <b>kapalı (0)</b> ya <b>açık (1)</b>. Arası yoktur.</p>"
            "<p>Kuantum bilgisayarın bitine <b>kübit</b> denir. Soldaki kürede ok yukarıyı "
            "gösteriyor: bu <b>|0⟩</b> durumu (“ket sıfır” diye okunur). Aşağısı <b>|1⟩</b>.</p>"
            "<p>Klasik bitteki “anahtarı çevirme” işleminin kuantum karşılığı <b>X</b> kapısıdır.</p>"),
        "m1.s1.task": "<b>X</b> düğmesine bas ve okun |1⟩'e dönüşünü izle.",
        "m1.s2.title": "Kübit bir küre üzerinde yaşar",
        "m1.s2.body": (
            "<p>İşte farkın başladığı yer: bir bit yalnızca iki kutuptan birinde olabilir, ama "
            "bir kübitin oku <b>kürenin üzerindeki herhangi bir noktayı</b> gösterebilir. "
            "Bu küreye <b>Bloch küresi</b> denir.</p>"
            "<p><b>θ</b> okun kuzey kutbundan ne kadar uzaklaştığını söyler. θ = 0° → |0⟩, "
            "θ = 180° → |1⟩. Arada kalan her nokta, ikisinin bir <b>karışımıdır</b>.</p>"
            "<p>İpucu: küreyi farenle tutup döndürebilirsin.</p>"),
        "m1.s2.task": "θ kaydırıcısını <b>90°</b>'ye getir — ok ekvatora insin.",
        "m1.s3.title": "Süperpozisyon",
        "m1.s3.body": (
            "<p>Ok ekvatordayken kübit ne 0 ne 1'dir: ikisinin <b>süperpozisyonundadır</b>. "
            "Bu “aynı anda hem 0 hem 1” demek değildir; ölçülene kadar sonucun "
            "<b>olasılık genliklerini</b> taşır.</p>"
            "<p>Süperpozisyon yaratmanın en ünlü yolu <b>H (Hadamard)</b> kapısıdır. "
            "Kübiti |0⟩'a geri aldık.</p>"),
        "m1.s3.task": "<b>H</b> kapısına bas. Sağdaki olasılıkların %50 / %50 olduğuna bak.",
        "m1.s4.title": "Ölçüm: zar atılır",
        "m1.s4.body": (
            "<p>Bir kübite baktığında (ölçtüğünde) okun yönünü göremezsin. Yalnızca <b>0</b> ya da "
            "<b>1</b> görürsün — tıpkı bir yazı-tura gibi.</p>"
            "<p>Hangisinin geleceği rastgeledir; şansları okun yerine bağlıdır. "
            "Ölçümden sonra kübit çıkan sonuca <b>çöker</b>: ok o kutba atlar ve süperpozisyon kaybolur.</p>"),
        "m1.s4.task": "<b>🎲 Bir kez ölç</b>'e bas. Sonra H'ye basıp birkaç kez daha dene.",
        "m1.s5.title": "Olasılığı görmek için çok kez ölç",
        "m1.s5.body": (
            "<p>Tek bir ölçüm sana olasılığı söylemez. Gerçek kuantum bilgisayarlar bu yüzden aynı "
            "devreyi <b>yüzlerce, binlerce kez</b> çalıştırır (bunlara <i>shot</i> denir) ve "
            "sonuçları sayar.</p>"
            "<p>“1000 kez ölç” aynı kübitten 1000 tane hazırlayıp her birini ölçer; senin "
            "kübitine dokunmaz.</p>"),
        "m1.s5.task": "<b>H</b> uygulanmış bir kübitte <b>📊 1000 kez ölç</b>'e bas: yaklaşık 500 / 500 göreceksin.",
        "m1.s6.title": "Faz: görünmeyen ama önemli",
        "m1.s6.body": (
            "<p>Ok ekvator üzerinde dönebilir. Bu dönüşe <b>faz</b> (φ) denir. Faz, 0/1 "
            "olasılıklarını <b>değiştirmez</b> — ama kuantum algoritmalarının bütün gücü buradan gelir; "
            "ileride dalgalar gibi birbirini güçlendiren ve sönümleyen fazları göreceğiz.</p>"
            "<p><b>Z</b>, <b>S</b> ve <b>T</b> kapıları oku z ekseni etrafında döndürür. Kübiti |+⟩'ya koyduk.</p>"),
        "m1.s6.task": "Oku ekvatorun tam karşı tarafına (<b>|−⟩</b>) götür. İpucu: Z ya da iki kez S.",
        "m1.s7.title": "Mini sınav",
        "m1.s7.body": (
            "<p>Artık okun yeri ile olasılıklar arasındaki bağı biliyorsun: ok güneye yaklaştıkça "
            "1 çıkma ihtimali artar.</p>"
            "<p>Formül: <b>P(1) = sin²(θ/2)</b>.</p>"),
        "m1.s7.task": "θ kaydırıcısıyla <b>1 gelme olasılığını %75</b> yap.",
        "m1.s8.title": "Tebrikler!",
        "m1.s8.body": (
            "<p>Bir kübitin bütün temel fikirlerini öğrendin:</p>"
            "<ul><li>kübit = Bloch küresi üzerinde bir ok</li>"
            "<li>süperpozisyon = kutuplar arasındaki durumlar</li>"
            "<li>ölçüm = rastgele 0/1 ve çöküş</li>"
            "<li>faz = olasılığı değiştirmeyen gizli dönüş</li>"
            "<li>kapılar = kürenin dönüşleri</li></ul>"
            "<p>Serbestçe denemeye devam edebilirsin. Sıradaki modül: <b>Kuantum kapıları</b>.</p>"),
        "m1.s8.task": "",
        'menu.file': '&Dosya',
        'menu.view': '&Görünüm',
        'menu.learn': 'Ö&ğren',
        'menu.settings': '&Ayarlar',
        'menu.help': '&Yardım',
        'act.reset': 'Kübiti sıfırla',
        'act.save': 'Durumu kaydet…',
        'act.open': 'Durumu aç…',
        'act.shot': 'Ekran görüntüsü kaydet…',
        'act.quit': 'Çıkış',
        'act.theme': 'Tema',
        'act.lang': 'Dil',
        'act.size': 'Yazı boyutu',
        'act.full': 'Tam ekran',
        'act.view0': 'Küre görünümünü sıfırla',
        'size.0.9': 'Küçük',
        'size.1.0': 'Normal',
        'size.1.15': 'Büyük',
        'size.1.3': 'Çok büyük',
        'act.modules': 'Modüller',
        'act.glossary': 'Sözlük…',
        'act.explain': 'Açıkla modu',
        'act.level': 'Anlatım seviyesi',
        'act.prev': 'Önceki ders adımı',
        'act.next': 'Sonraki ders adımı',
        'act.restart': 'Dersi baştan başlat',
        'act.settings': 'Ayarlar…',
        'act.resetset': 'Ayarları sıfırla…',
        'act.update': 'Güncellemeleri denetle…',
        'act.keys': 'Klavye kısayolları…',
        'act.about': 'qubitz hakkında',
        'act.web': 'Web',
        'level.basic': 'Basit',
        'level.standard': 'Orta',
        'level.expert': 'Uzman',
        'level.tip': 'Basit: benzetmelerle, matematik yok · Orta: kavramlar · Uzman: matris ve formüller',
        'explain.btn': '? Açıkla',
        'explain.tip': 'Açıkla modu (F1): açıkken tıkladığın her şeyin açıklaması açılır, düğmeler çalışmaz. Kapalıyken de sağ tıklayarak her şeyin açıklamasını görebilirsin.',
        'explain.on': 'Açıkla modu açık — bir şeye tıkla, ne olduğunu anlatayım. Kapatmak için F1.',
        'hint.click': 'Tıkla: açıklama',
        'hint.sphere': 'Küreyi sürükleyerek döndür · bir noktaya ya da oka tıkla: açıklaması açılır · sağ tık her yerde açıklar',
        'pop.related': 'İlgili:',
        'pop.show': 'Kürede göster',
        'pop.apply': '{g} kapısını uygula',
        'pop.glossary': 'Sözlükte aç',
        'gl.title': 'Sözlük',
        'gl.search': 'Ara…',
        'basic.prob': 'Ölçersen: %{p0} ihtimalle <b>0</b>, %{p1} ihtimalle <b>1</b> gelir.',
        'expert.lastgate': 'Son kapı',
        'expert.expect': 'Beklenen değerler',
        'set.title': 'Ayarlar',
        'set.lang': 'Arayüz dili',
        'set.theme': 'Tema',
        'set.size': 'Yazı boyutu',
        'set.level': 'Anlatım seviyesi',
        'set.speed': 'Animasyon hızı',
        'set.update': 'Açılışta yeni sürümü denetle',
        'set.defaults': 'Varsayılanlar',
        'set.save': 'Kaydet',
        'set.cancel': 'İptal',
        'speed.0.5': 'Yavaş',
        'speed.1.0': 'Normal',
        'speed.1.5': 'Hızlı',
        'speed.2.0': 'Çok hızlı',
        'set.resetq': 'Bütün ayarlar varsayılana dönsün mü?',
        'up.title': 'Güncelleme',
        'up.checking': 'Yeni sürüm denetleniyor…',
        'up.latest': 'En güncel sürümü kullanıyorsun ({v}).',
        'up.new': 'Yeni sürüm var: {new} (kurulu: {cur}).',
        'up.fail': 'Sürüm bilgisi alınamadı: {e}',
        'up.cmd': 'Güncellemek için şu komutu çalıştır:',
        'up.run': 'Şimdi güncelle',
        'up.dev': 'Bu bir geliştirici kurulumu (kaynak klasörden, düzenlenebilir). Güncellemek için klasörde git pull yap.',
        'up.done': 'Güncelleme bitti. Yeni sürüm qubitz yeniden açılınca çalışır.',
        'up.err': 'Güncelleme başarısız oldu:',
        'up.badge': 'Yeni sürüm {v} — güncelle',
        'up.copy': 'Komutu kopyala',
        'up.close': 'Kapat',
        'ab.title': 'qubitz hakkında',
        'ab.desc': 'Kuantum bilgisayarların nasıl çalıştığını dokunarak öğreten eğitici simülatör.',
        'ab.author': 'Yazar',
        'ab.license': 'Lisans',
        'ab.fonts': 'Yazı tipleri SIL Open Font License ile dağıtılır.',
        'ab.libs': 'Bileşenler',
        'ab.links': 'Bağlantılar',
        'keys.title': 'Klavye kısayolları',
        'keys.key': 'Tuş',
        'keys.does': 'Ne yapar',
        'keys.gates': 'Kapıyı uygula',
        'keys.m': 'Bir kez ölç',
        'keys.sm': '1000 kez ölç',
        'file.json': 'qubitz durumu (*.json)',
        'file.png': 'PNG resmi (*.png)',
        'file.bad': 'Dosya okunamadı: {e}',
        'file.saved': 'Kaydedildi: {p}',
        'st.version': 'qubitz {v}',
        'm1.s1.expert': "Klasik bit {0,1} kümesinden değer alır. Kübit ise ℂ²'de birim vektördür: |ψ⟩ = α|0⟩ + β|1⟩, |α|²+|β|² = 1. X = σₓ = [[0,1],[1,0]]; X|0⟩ = |1⟩.",
        'm1.s2.expert': "|ψ⟩ = cos(θ/2)|0⟩ + e^{iφ}sin(θ/2)|1⟩ ↔ r = (sinθcosφ, sinθsinφ, cosθ). θ = 90°'de z = cosθ = 0.",
        'm1.s3.expert': "H = (1/√2)[[1,1],[1,−1]]; H|0⟩ = |+⟩ = (|0⟩+|1⟩)/√2. Kürede (x̂+ẑ)/√2 ekseni etrafında π dönüşü: z ekseni x'e gider.",
        'm1.s4.expert': 'Born kuralı: P(k) = |⟨k|ψ⟩|². Lüders: |ψ⟩ → |k⟩. Ölçüm birimsel değildir; φ bilgisi kaybolur.',
        'm1.s5.expert': 'n₀ ~ Binom(N, p₀); σ = √(Np₀(1−p₀)) ≈ 15.8 (N = 1000, p₀ = ½). Tahminin hatası 1/√N ile küçülür.',
        'm1.s6.expert': 'Z = diag(1,−1), S = diag(1,i), T = diag(1,e^{iπ/4}); hepsi Rz(·) (global faz dışında). Z|+⟩ = |−⟩. ⟨Z⟩ değişmez, ⟨X⟩ ve ⟨Y⟩ döner.',
        'm1.s7.expert': 'P(1) = sin²(θ/2) = 3/4 ⇒ θ/2 = 60° ⇒ θ = 120°. Eşdeğeri: ⟨Z⟩ = cosθ = −1/2.',
        'm1.s8.expert': 'Tek kübitin durum uzayı ℂP¹ ≅ S²; kapılar SU(2) ≅ S³, kürede SO(3) dönmeleri. Sıradaki: çok kübit, tensör çarpımı ℂ²⊗ℂ² ve dolanıklık.',
        # ---- CLI ----
        "cli.state": "Durum",
        "cli.prob": "Olasılıklar",
        "cli.bloch": "Bloch vektörü",
        "cli.angles": "Açılar",
        "cli.measure": "{n} ölçüm",
    },
    "en": {
        "app.subtitle": "How quantum computers work — learn by touching",
        "nav.title": "Modules",
        "nav.m1": "1 · Qubit and the Bloch sphere",
        "nav.m2": "2 · Quantum gates",
        "nav.m3": "3 · Measurement and probability",
        "nav.m4": "4 · Entanglement",
        "nav.m5": "5 · Circuit editor",
        "nav.m6": "6 · Algorithms",
        "nav.m7": "7 · Noise and decoherence",
        "nav.soon": "soon",
        "lang": "Language",
        "theme.label": "Theme",
        "theme.klasik": "Classic",
        "theme.kagit": "Paper",
        "theme.gece": "Night",
        "theme.kuzey": "Nord",
        "theme.kehribar": "Amber",
        "theme.lab": "Lab",
        "theme.gul": "Rose",
        "sphere.hint": "Drag the sphere with your mouse to rotate · double-click: default view",
        "ctl.gates": "Gates",
        "ctl.angles": "Set it yourself",
        "ctl.theta": "θ (distance from the pole)",
        "ctl.phi": "φ (turn around the equator / phase)",
        "ctl.reset": "↺ Back to |0⟩",
        "ctl.history": "Applied:",
        "ctl.history.empty": "no gates applied yet",
        "st.title": "Qubit state",
        "st.prob": "What will a measurement give?",
        "st.measure": "🎲 Measure once",
        "st.sample": "📊 Measure 1000 times",
        "st.result": "Result: {r} — the qubit has collapsed to |{r}⟩.",
        "st.sample.result": "1000 identical qubits prepared and measured: {z}× 0, {o}× 1.",
        "st.sample.empty": "Press “Measure 1000 times” for a histogram.",
        "les.step": "Step {i} / {n}",
        "les.prev": "◀ Back",
        "les.next": "Next ▶",
        "les.task": "🎯 Task",
        "les.done": "✅ Great, task complete!",
        "gate.X": "X — the “quantum NOT”. Swaps |0⟩ ↔ |1⟩. Turns the sphere 180° around the x axis.",
        "gate.Y": "Y — flips both bit and phase. 180° around the y axis.",
        "gate.Z": "Z — phase flip: changes the sign of |1⟩. 180° around z. Probabilities stay the same!",
        "gate.H": "H (Hadamard) — the superposition gate. Moves |0⟩ to the equator, 50% / 50%.",
        "gate.S": "S — a 90° phase turn around the z axis.",
        "gate.T": "T — a 45° phase turn around the z axis.",
        "m1.s1.title": "Classical bit: 0 or 1",
        "m1.s1.body": (
            "<p>The computers you know use <b>bits</b>. A bit is like a light switch: either "
            "<b>off (0)</b> or <b>on (1)</b>. Nothing in between.</p>"
            "<p>A quantum computer's bit is called a <b>qubit</b>. On the sphere to the left the "
            "arrow points up: that is the state <b>|0⟩</b> (read “ket zero”). Down is <b>|1⟩</b>.</p>"
            "<p>The quantum version of flipping the switch is the <b>X</b> gate.</p>"),
        "m1.s1.task": "Press <b>X</b> and watch the arrow turn to |1⟩.",
        "m1.s2.title": "A qubit lives on a sphere",
        "m1.s2.body": (
            "<p>Here is where the difference begins: a bit can only sit at one of two poles, but a "
            "qubit's arrow can point to <b>any point on the sphere</b>. This is the "
            "<b>Bloch sphere</b>.</p>"
            "<p><b>θ</b> tells how far the arrow is from the north pole. θ = 0° → |0⟩, "
            "θ = 180° → |1⟩. Every point in between is a <b>blend</b> of the two.</p>"
            "<p>Tip: you can grab the sphere with the mouse and rotate it.</p>"),
        "m1.s2.task": "Move the θ slider to <b>90°</b> — bring the arrow down to the equator.",
        "m1.s3.title": "Superposition",
        "m1.s3.body": (
            "<p>With the arrow on the equator the qubit is neither 0 nor 1: it is in a "
            "<b>superposition</b> of both. That doesn't mean “0 and 1 at the same time”; until it is "
            "measured it carries the <b>probability amplitudes</b> of the outcomes.</p>"
            "<p>The most famous way to create superposition is the <b>H (Hadamard)</b> gate. "
            "We have put the qubit back to |0⟩.</p>"),
        "m1.s3.task": "Press <b>H</b>. Check that the probabilities on the right are 50% / 50%.",
        "m1.s4.title": "Measurement: the dice are rolled",
        "m1.s4.body": (
            "<p>When you look at (measure) a qubit you cannot see the arrow. You only see <b>0</b> or "
            "<b>1</b> — just like a coin toss.</p>"
            "<p>Which one comes up is random; the odds depend on where the arrow is. After the "
            "measurement the qubit <b>collapses</b> to the result: the arrow jumps to that pole and the "
            "superposition is gone.</p>"),
        "m1.s4.task": "Press <b>🎲 Measure once</b>. Then press H and try a few more times.",
        "m1.s5.title": "Measure many times to see the odds",
        "m1.s5.body": (
            "<p>One measurement doesn't tell you the probability. That's why real quantum computers run "
            "the same circuit <b>hundreds or thousands of times</b> (called <i>shots</i>) and count the "
            "results.</p>"
            "<p>“Measure 1000 times” prepares 1000 copies of the qubit and measures each; your own "
            "qubit is left untouched.</p>"),
        "m1.s5.task": "On a qubit with <b>H</b> applied, press <b>📊 Measure 1000 times</b>: you'll see about 500 / 500.",
        "m1.s6.title": "Phase: invisible but important",
        "m1.s6.body": (
            "<p>The arrow can turn around the equator. This turn is the <b>phase</b> (φ). Phase does "
            "<b>not</b> change the 0/1 probabilities — yet all the power of quantum algorithms comes "
            "from it; later we'll see phases reinforce and cancel each other like waves.</p>"
            "<p>The <b>Z</b>, <b>S</b> and <b>T</b> gates turn the arrow around the z axis. We have put "
            "the qubit at |+⟩.</p>"),
        "m1.s6.task": "Take the arrow to the opposite side of the equator (<b>|−⟩</b>). Hint: Z, or S twice.",
        "m1.s7.title": "Mini quiz",
        "m1.s7.body": (
            "<p>Now you know how the arrow's position and the probabilities are linked: the closer the "
            "arrow gets to the south pole, the likelier a 1 becomes.</p>"
            "<p>Formula: <b>P(1) = sin²(θ/2)</b>.</p>"),
        "m1.s7.task": "Use the θ slider to make the <b>probability of 1 equal 75%</b>.",
        "m1.s8.title": "Congratulations!",
        "m1.s8.body": (
            "<p>You've learned all the basic ideas of a single qubit:</p>"
            "<ul><li>qubit = an arrow on the Bloch sphere</li>"
            "<li>superposition = the states between the poles</li>"
            "<li>measurement = a random 0/1 and a collapse</li>"
            "<li>phase = a hidden turn that leaves the odds unchanged</li>"
            "<li>gates = rotations of the sphere</li></ul>"
            "<p>Keep experimenting freely. Next module: <b>Quantum gates</b>.</p>"),
        "m1.s8.task": "",
        'menu.file': '&File',
        'menu.view': '&View',
        'menu.learn': '&Learn',
        'menu.settings': '&Settings',
        'menu.help': '&Help',
        'act.reset': 'Reset the qubit',
        'act.save': 'Save state…',
        'act.open': 'Open state…',
        'act.shot': 'Save screenshot…',
        'act.quit': 'Quit',
        'act.theme': 'Theme',
        'act.lang': 'Language',
        'act.size': 'Text size',
        'act.full': 'Full screen',
        'act.view0': 'Reset sphere view',
        'size.0.9': 'Small',
        'size.1.0': 'Normal',
        'size.1.15': 'Large',
        'size.1.3': 'Extra large',
        'act.modules': 'Modules',
        'act.glossary': 'Glossary…',
        'act.explain': 'Explain mode',
        'act.level': 'Explanation level',
        'act.prev': 'Previous lesson step',
        'act.next': 'Next lesson step',
        'act.restart': 'Restart the lesson',
        'act.settings': 'Settings…',
        'act.resetset': 'Reset settings…',
        'act.update': 'Check for updates…',
        'act.keys': 'Keyboard shortcuts…',
        'act.about': 'About qubitz',
        'act.web': 'Web',
        'level.basic': 'Basic',
        'level.standard': 'Standard',
        'level.expert': 'Expert',
        'level.tip': 'Basic: comparisons, no maths · Standard: the ideas · Expert: matrices and formulas',
        'explain.btn': '? Explain',
        'explain.tip': "Explain mode (F1): while it is on, clicking anything opens its explanation and buttons don't act. When it is off you can still right-click anything to see its explanation.",
        'explain.on': "Explain mode is on — click anything and I'll tell you what it is. F1 turns it off.",
        'hint.click': 'Click: explanation',
        'hint.sphere': 'Drag to rotate the sphere · click a point or the arrow to explain it · right-click explains anything',
        'pop.related': 'Related:',
        'pop.show': 'Show on the sphere',
        'pop.apply': 'Apply the {g} gate',
        'pop.glossary': 'Open in glossary',
        'gl.title': 'Glossary',
        'gl.search': 'Search…',
        'basic.prob': 'If you measure: <b>0</b> comes up {p0}% of the time, <b>1</b> {p1}% of the time.',
        'expert.lastgate': 'Last gate',
        'expert.expect': 'Expectation values',
        'set.title': 'Settings',
        'set.lang': 'Interface language',
        'set.theme': 'Theme',
        'set.size': 'Text size',
        'set.level': 'Explanation level',
        'set.speed': 'Animation speed',
        'set.update': 'Check for a new version at start',
        'set.defaults': 'Defaults',
        'set.save': 'Save',
        'set.cancel': 'Cancel',
        'speed.0.5': 'Slow',
        'speed.1.0': 'Normal',
        'speed.1.5': 'Fast',
        'speed.2.0': 'Very fast',
        'set.resetq': 'Reset all settings to their defaults?',
        'up.title': 'Update',
        'up.checking': 'Checking for a new version…',
        'up.latest': 'You are on the latest version ({v}).',
        'up.new': 'A new version is available: {new} (installed: {cur}).',
        'up.fail': 'Could not get version information: {e}',
        'up.cmd': 'To update, run this command:',
        'up.run': 'Update now',
        'up.dev': 'This is a developer install (editable, from a source folder). Update it with git pull in that folder.',
        'up.done': 'Update finished. The new version runs when qubitz is opened again.',
        'up.err': 'The update failed:',
        'up.badge': 'New version {v} — update',
        'up.copy': 'Copy command',
        'up.close': 'Close',
        'ab.title': 'About qubitz',
        'ab.desc': 'An educational simulator that teaches how quantum computers work, by touching them.',
        'ab.author': 'Author',
        'ab.license': 'Licence',
        'ab.fonts': 'Fonts are distributed under the SIL Open Font License.',
        'ab.libs': 'Components',
        'ab.links': 'Links',
        'keys.title': 'Keyboard shortcuts',
        'keys.key': 'Key',
        'keys.does': 'What it does',
        'keys.gates': 'Apply the gate',
        'keys.m': 'Measure once',
        'keys.sm': 'Measure 1000 times',
        'file.json': 'qubitz state (*.json)',
        'file.png': 'PNG image (*.png)',
        'file.bad': 'Could not read the file: {e}',
        'file.saved': 'Saved: {p}',
        'st.version': 'qubitz {v}',
        'm1.s1.expert': 'A classical bit takes a value in {0,1}. A qubit is a unit vector in ℂ²: |ψ⟩ = α|0⟩ + β|1⟩, |α|²+|β|² = 1. X = σₓ = [[0,1],[1,0]]; X|0⟩ = |1⟩.',
        'm1.s2.expert': '|ψ⟩ = cos(θ/2)|0⟩ + e^{iφ}sin(θ/2)|1⟩ ↔ r = (sinθcosφ, sinθsinφ, cosθ). At θ = 90°, z = cosθ = 0.',
        'm1.s3.expert': 'H = (1/√2)[[1,1],[1,−1]]; H|0⟩ = |+⟩ = (|0⟩+|1⟩)/√2. On the sphere a π turn around (x̂+ẑ)/√2: the z axis goes to x.',
        'm1.s4.expert': 'Born rule: P(k) = |⟨k|ψ⟩|². Lüders: |ψ⟩ → |k⟩. Measurement is not unitary; the information in φ is lost.',
        'm1.s5.expert': "n₀ ~ Binomial(N, p₀); σ = √(Np₀(1−p₀)) ≈ 15.8 (N = 1000, p₀ = ½). The estimate's error shrinks like 1/√N.",
        'm1.s6.expert': 'Z = diag(1,−1), S = diag(1,i), T = diag(1,e^{iπ/4}); all are Rz(·) up to global phase. Z|+⟩ = |−⟩. ⟨Z⟩ stays, ⟨X⟩ and ⟨Y⟩ rotate.',
        'm1.s7.expert': 'P(1) = sin²(θ/2) = 3/4 ⇒ θ/2 = 60° ⇒ θ = 120°. Equivalently ⟨Z⟩ = cosθ = −1/2.',
        'm1.s8.expert': "A single qubit's state space is ℂP¹ ≅ S²; gates are SU(2) ≅ S³, acting as SO(3) rotations of the sphere. Next: many qubits, the tensor product ℂ²⊗ℂ² and entanglement.",
        "cli.state": "State",
        "cli.prob": "Probabilities",
        "cli.bloch": "Bloch vector",
        "cli.angles": "Angles",
        "cli.measure": "{n} measurements",
    },
}

def _merge() -> None:
    from .content import ui_translations as ui
    from .content.modules_text import EN, TR
    STRINGS["tr"].update(TR)
    STRINGS["en"].update(EN)
    import re
    for i, lang in enumerate(ui.LANGS):
        rows = {key: row[i] for key, row in ui.T.items()}
        if lang in ui.RTL:   # keep kets like |0⟩ left-to-right inside right-to-left text
            rows = {k: re.sub(r"(\|[^|⟩]*⟩)", "\u2066\\1\u2069", v) for k, v in rows.items()}
        STRINGS[lang] = rows
        LANGUAGES[lang] = ui.NAMES[lang]


def is_rtl(lang: str | None = None) -> bool:
    from .content.ui_translations import RTL
    return (lang or language()) in RTL


_merge()

_lang = None


def language() -> str:
    global _lang
    if _lang is None:
        lang = settings.get("language", "en")
        _lang = lang if lang in STRINGS else "en"
    return _lang


def set_language(lang: str) -> None:
    global _lang
    if lang in STRINGS:
        _lang = lang
        settings.set("language", lang)


def t(key: str, **kw) -> str:
    text = STRINGS.get(language(), {}).get(key) or STRINGS["en"].get(key) or key
    return text.format(**kw) if kw else text
