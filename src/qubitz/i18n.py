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
        "cli.state": "State",
        "cli.prob": "Probabilities",
        "cli.bloch": "Bloch vector",
        "cli.angles": "Angles",
        "cli.measure": "{n} measurements",
    },
}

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
