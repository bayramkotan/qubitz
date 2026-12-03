"""Concept cards (Qt-free): what every thing on the screen means, at three levels.

Each concept has, per language:
  title     – name shown on the card
  short     – one-line definition (also used as a hover hint)
  basic     – no maths, everyday comparisons
  standard  – the normal explanation
  expert    – the mathematics
and, language-free:
  related   – other concept ids shown as chips under the card
  action    – optional demo on the sphere: ("state", "plus") / ("gate", "H")
  terms     – words (lower case, both languages) that link lesson text to this card
"""
from __future__ import annotations

LEVELS = ("basic", "standard", "expert")

C: dict[str, dict] = {}


def _c(cid, *, related=(), action=None, terms=(), tr, en):
    C[cid] = {"related": list(related), "action": action, "terms": list(terms), "tr": tr, "en": en}


# --------------------------------------------------------------------------- basics
_c("bit", related=("qubit", "measurement"), terms=("bit", "klasik bit", "classical bit"),
   tr=dict(title="Bit", short="Bilgisayarın en küçük bilgi birimi: 0 ya da 1.",
           basic="Bir ışık anahtarı düşün: ya kapalıdır (0) ya açıktır (1). Bilgisayarındaki her şey — fotoğraflar, yazılar, oyunlar — milyarlarca böyle anahtardan oluşur.",
           standard="Klasik bit her an kesin olarak 0 ya da 1'dir. Ona bakmak değerini değiştirmez; kopyalanabilir, istediğin kadar okunabilir.",
           expert="Klasik bit {0, 1} kümesinden bir değerdir. n bit 2<sup>n</sup> durumdan <b>yalnızca birinde</b> bulunur. Olasılıksal bir bit bile yalnızca negatif olmayan olasılıklar (p₀, p₁) taşır; kübitten farkı, karmaşık genliklerin girişim yapabilmesidir."),
   en=dict(title="Bit", short="A computer's smallest piece of information: 0 or 1.",
           basic="Think of a light switch: it is either off (0) or on (1). Everything on your computer — photos, text, games — is made of billions of such switches.",
           standard="A classical bit is definitely 0 or 1 at every moment. Looking at it does not change it; it can be copied and read as often as you like.",
           expert="A classical bit takes a value in {0, 1}. n bits sit in <b>exactly one</b> of 2<sup>n</sup> states. Even a probabilistic bit carries only non-negative probabilities (p₀, p₁); a qubit differs because complex amplitudes can interfere."))

_c("qubit", related=("bit", "bloch", "superposition", "measurement"), terms=("kübit", "qubit"),
   tr=dict(title="Kübit", short="Kuantum bilgisayarın biti: 0, 1 ya da ikisinin karışımı olabilir.",
           basic="Kübit, dönen bir yazı-tura parası gibidir: havadayken ne yazıdır ne tura. Yere düşünce (ölçünce) birine karar verir.",
           standard="Kübit 0 ve 1'in yanı sıra bunların her türlü “karışımında” bulunabilir. Bu karışım, Bloch küresi üzerindeki bir okla gösterilir. Ölçüldüğünde yine de yalnızca 0 ya da 1 verir.",
           expert="Kübit, iki boyutlu karmaşık Hilbert uzayında birim vektördür: |ψ⟩ = α|0⟩ + β|1⟩, |α|² + |β|² = 1. Global faz fiziksel olmadığından durumlar Bloch küresiyle (S²) birebir eşlenir."),
   en=dict(title="Qubit", short="A quantum computer's bit: it can be 0, 1 or a blend of both.",
           basic="A qubit is like a spinning coin: while it spins it is neither heads nor tails. When it lands (when you measure it) it picks one.",
           standard="Besides 0 and 1 a qubit can be in any “blend” of the two. That blend is drawn as an arrow on the Bloch sphere. When measured it still gives only 0 or 1.",
           expert="A qubit is a unit vector in a two-dimensional complex Hilbert space: |ψ⟩ = α|0⟩ + β|1⟩, |α|² + |β|² = 1. Global phase is unphysical, so states map one-to-one onto the Bloch sphere (S²)."))

_c("bloch", related=("arrow", "theta", "phi", "axes"), terms=("bloch küresi", "bloch sphere", "küre", "sphere"),
   tr=dict(title="Bloch küresi", short="Bir kübitin bütün olası durumlarını gösteren küre.",
           basic="Dünya haritası gibi düşün: kuzey kutbu 0, güney kutbu 1. Kübitin oku bu kürenin üstünde herhangi bir noktayı gösterebilir. Küreyi farenle döndürebilirsin.",
           standard="Kürenin her noktası bir kübit durumudur. Kutuplar |0⟩ ve |1⟩; ekvator, 0 ve 1'in eşit karıştığı durumlar. Okun kutuptan uzaklığı (θ) olasılıkları, ekvator etrafındaki dönüşü (φ) fazı belirler.",
           expert="|ψ⟩ = cos(θ/2)|0⟩ + e^{iφ} sin(θ/2)|1⟩ ↦ r = (sinθ cosφ, sinθ sinφ, cosθ). Bileşenler Pauli beklenen değerleridir: x = ⟨X⟩, y = ⟨Y⟩, z = ⟨Z⟩. Tek-kübit kapıları SU(2) → SO(3) ile kürenin dönmeleridir."),
   en=dict(title="Bloch sphere", short="A sphere that shows every possible state of one qubit.",
           basic="Think of a globe: the north pole is 0, the south pole is 1. The qubit's arrow can point to any spot on this globe. You can turn it with the mouse.",
           standard="Every point of the sphere is a qubit state. The poles are |0⟩ and |1⟩; the equator holds the even blends of 0 and 1. The arrow's distance from the pole (θ) sets the odds, its turn around the equator (φ) sets the phase.",
           expert="|ψ⟩ = cos(θ/2)|0⟩ + e^{iφ} sin(θ/2)|1⟩ ↦ r = (sinθ cosφ, sinθ sinφ, cosθ). The components are Pauli expectation values: x = ⟨X⟩, y = ⟨Y⟩, z = ⟨Z⟩. Single-qubit gates are rotations of the sphere via SU(2) → SO(3)."))

_c("arrow", related=("bloch", "theta", "phi"), terms=("ok", "arrow", "durum vektörü", "state vector"),
   tr=dict(title="Durum oku", short="Kübitin şu anki durumu: okun gösterdiği nokta.",
           basic="Ok, kübitin “nereye baktığını” gösterir. Yukarı bakıyorsa 0, aşağı bakıyorsa 1, ortadaysa ikisinin karışımı.",
           standard="Okun ucu kürenin yüzeyindeki bir noktadır; bu nokta kübitin durumudur. Kapılar oku döndürür, ölçüm ise oku bir kutba zıplatır. Arkasında bıraktığı iz, son hareketin yolunu gösterir.",
           expert="Ok Bloch vektörüdür: r = ⟨ψ|σ⃗|ψ⟩, saf durumlarda |r| = 1. Karışık durumlarda (gürültü, Modül 7) ok kısalır: ρ = (I + r·σ⃗)/2, |r| < 1."),
   en=dict(title="State arrow", short="The qubit's current state: the point the arrow touches.",
           basic="The arrow shows where the qubit is “looking”. Up means 0, down means 1, in between means a blend of both.",
           standard="The arrow's tip is a point on the sphere's surface; that point is the qubit's state. Gates turn the arrow, a measurement makes it jump to a pole. The trail it leaves shows the path of the last move.",
           expert="The arrow is the Bloch vector r = ⟨ψ|σ⃗|ψ⟩, with |r| = 1 for pure states. For mixed states (noise, module 7) it shrinks: ρ = (I + r·σ⃗)/2, |r| < 1."))

_c("axes", related=("bloch", "ketplus", "ketplusi", "ket0"), terms=("eksen", "axis", "axes"),
   tr=dict(title="x, y, z eksenleri", short="Küredeki üç yön; her biri iki karşıt durumu birleştirir.",
           basic="z ekseni 0 ile 1'i, x ekseni |+⟩ ile |−⟩'yi, y ekseni |+i⟩ ile |−i⟩'yi birleştirir. Kapılar oku bu eksenler etrafında döndürür.",
           standard="Her eksenin iki ucunda birbirinin tam zıttı olan iki durum durur. z ekseni “ölçüm ekseni”dir: okun z'deki yüksekliği 0 ve 1 olasılıklarını verir. X, Y, Z kapıları adlarını döndürdükleri eksenden alır.",
           expert="Eksenler Pauli operatörlerinin özvektör çiftleridir: Z → {|0⟩, |1⟩}, X → {|+⟩, |−⟩}, Y → {|+i⟩, |−i⟩}. Okun eksen üzerindeki izdüşümü o operatörün beklenen değeridir; P(0) = (1 + z)/2."),
   en=dict(title="x, y, z axes", short="The three directions of the sphere; each joins two opposite states.",
           basic="The z axis joins 0 and 1, the x axis joins |+⟩ and |−⟩, the y axis joins |+i⟩ and |−i⟩. Gates turn the arrow around these axes.",
           standard="Each axis has two exactly opposite states at its ends. z is the “measurement axis”: the arrow's height along z gives the odds of 0 and 1. The X, Y, Z gates are named after the axis they turn around.",
           expert="The axes are the eigenvector pairs of the Pauli operators: Z → {|0⟩, |1⟩}, X → {|+⟩, |−⟩}, Y → {|+i⟩, |−i⟩}. The arrow's projection on an axis is that operator's expectation value; P(0) = (1 + z)/2."))

# --------------------------------------------------------------------------- named states
for cid, ket, act, tr_t, en_t, tr_b, en_b, tr_s, en_s, ex in [
    ("ket0", "|0⟩", "zero", "|0⟩ — sıfır durumu", "|0⟩ — the zero state",
     "Kuzey kutbu. Ölçersen kesinlikle 0 çıkar — tıpkı kapalı bir anahtar gibi.",
     "The north pole. Measure it and you always get 0 — just like a switch that is off.",
     "Kübitler genellikle |0⟩'dan başlar. Ölçüm %100 olasılıkla 0 verir. “Ket sıfır” diye okunur; |⟩ işaretine ket denir.",
     "Qubits usually start in |0⟩. A measurement gives 0 with 100% probability. Read “ket zero”; the |⟩ bracket is called a ket.",
     "|0⟩ = (1, 0)ᵀ, Z|0⟩ = +|0⟩. θ = 0. Bloch vektörü (0, 0, 1)."),
    ("ket1", "|1⟩", "one", "|1⟩ — bir durumu", "|1⟩ — the one state",
     "Güney kutbu. Ölçersen kesinlikle 1 çıkar — açık bir anahtar gibi.",
     "The south pole. Measure it and you always get 1 — like a switch that is on.",
     "|0⟩'a X kapısı uygulanınca |1⟩ olur. Ölçüm %100 olasılıkla 1 verir.",
     "Applying X to |0⟩ gives |1⟩. A measurement gives 1 with 100% probability.",
     "|1⟩ = (0, 1)ᵀ, Z|1⟩ = −|1⟩. θ = π. Bloch vektörü (0, 0, −1)."),
    ("ketplus", "|+⟩", "plus", "|+⟩ — artı durumu", "|+⟩ — the plus state",
     "Ekvatorda, öne bakan nokta. Yazı-tura gibi: yarı yarıya 0 ya da 1.",
     "On the equator, facing front. Like a coin toss: half 0, half 1.",
     "|0⟩'a H kapısı uygulanınca |+⟩ olur. 0 ve 1 eşit olasılıklı (%50/%50) ve fazları aynıdır.",
     "Applying H to |0⟩ gives |+⟩. 0 and 1 are equally likely (50/50) and in phase.",
     "|+⟩ = (|0⟩ + |1⟩)/√2, X|+⟩ = +|+⟩. θ = π/2, φ = 0. Bloch (1, 0, 0)."),
    ("ketminus", "|−⟩", "minus", "|−⟩ — eksi durumu", "|−⟩ — the minus state",
     "Ekvatorda |+⟩'nın tam karşısı. O da yarı yarıya 0 ya da 1 verir!",
     "On the equator, opposite |+⟩. It too gives 0 or 1 half the time!",
     "|+⟩ ile |−⟩ aynı olasılıkları verir ama fazları terstir. Bu fark ölçümle görünmez; ancak bir H kapısından sonra ortaya çıkar (H|−⟩ = |1⟩).",
     "|+⟩ and |−⟩ give the same odds but opposite phases. The difference is invisible to a measurement; it appears only after an H gate (H|−⟩ = |1⟩).",
     "|−⟩ = (|0⟩ − |1⟩)/√2, X|−⟩ = −|−⟩. θ = π/2, φ = π. Bloch (−1, 0, 0)."),
    ("ketplusi", "|+i⟩", "plusi", "|+i⟩ — artı i durumu", "|+i⟩ — the plus-i state",
     "Ekvatorda, sağa bakan nokta. Yine yarı yarıya 0 ya da 1.",
     "On the equator, facing right. Again half 0, half 1.",
     "Faz farkı 90° (i) olan eşit karışım. |+⟩'ya S kapısı uygulanınca elde edilir.",
     "An even blend with a 90° (i) phase difference. You get it by applying S to |+⟩.",
     "|+i⟩ = (|0⟩ + i|1⟩)/√2, Y|+i⟩ = +|+i⟩. φ = π/2. Bloch (0, 1, 0)."),
    ("ketminusi", "|−i⟩", "minusi", "|−i⟩ — eksi i durumu", "|−i⟩ — the minus-i state",
     "Ekvatorda |+i⟩'nin tam karşısı.",
     "On the equator, opposite |+i⟩.",
     "Faz farkı −90° (−i) olan eşit karışım. |+⟩'ya S'nin tersi (S†) ya da üç kez S uygulanınca elde edilir.",
     "An even blend with a −90° (−i) phase difference. Apply S† (or S three times) to |+⟩.",
     "|−i⟩ = (|0⟩ − i|1⟩)/√2, Y|−i⟩ = −|−i⟩. φ = 3π/2. Bloch (0, −1, 0)."),
]:
    _c(cid, related=("bloch", "axes", "measurement"), action=("state", act), terms=(ket,),
       tr=dict(title=tr_t, short=tr_b.split(". ")[0].rstrip(".") + ".", basic=tr_b, standard=tr_s, expert=ex),
       en=dict(title=en_t, short=en_b.split(". ")[0].rstrip(".") + ".", basic=en_b, standard=en_s,
               expert=ex.replace("vektörü", "vector")))

# --------------------------------------------------------------------------- numbers on screen
_c("theta", related=("phi", "probability", "bloch"), terms=("θ", "theta"),
   tr=dict(title="θ (teta) — kutuptan uzaklık", short="Okun kuzey kutbundan ne kadar uzaklaştığı (0°–180°).",
           basic="θ = 0° ise ok yukarıda (0), 180° ise aşağıda (1), 90° ise tam ortada. θ büyüdükçe 1 gelme ihtimali artar.",
           standard="θ yalnızca olasılıkları belirler: 0 gelme olasılığı cos²(θ/2), 1 gelme olasılığı sin²(θ/2). Örneğin θ = 120° iken 1 gelme olasılığı %75'tir.",
           expert="|ψ⟩ = cos(θ/2)|0⟩ + e^{iφ} sin(θ/2)|1⟩. Yarım açı θ/2, kürenin iki katlı örtüsünden (SU(2) → SO(3)) gelir: kürede 180° karşıt olan |0⟩ ve |1⟩, Hilbert uzayında 90° ile diktir."),
   en=dict(title="θ (theta) — distance from the pole", short="How far the arrow is from the north pole (0°–180°).",
           basic="θ = 0° means the arrow points up (0), 180° down (1), 90° exactly in the middle. The bigger θ, the likelier a 1.",
           standard="θ alone sets the odds: the probability of 0 is cos²(θ/2), of 1 is sin²(θ/2). For example, at θ = 120° a 1 comes up 75% of the time.",
           expert="|ψ⟩ = cos(θ/2)|0⟩ + e^{iφ} sin(θ/2)|1⟩. The half angle θ/2 comes from the double cover SU(2) → SO(3): |0⟩ and |1⟩, opposite (180°) on the sphere, are orthogonal (90°) in Hilbert space."))

_c("phi", related=("phase", "theta", "S", "T", "Z"), terms=("φ", "phi"),
   tr=dict(title="φ (fi) — faz açısı", short="Okun ekvator etrafındaki dönüşü (0°–360°): faz.",
           basic="φ, okun saat ibresi gibi etrafta dönmesidir. Bu dönüş 0 ya da 1 gelme ihtimalini değiştirmez — ama kuantum hesaplamanın sihri buradan gelir.",
           standard="φ, |1⟩ bileşeninin |0⟩'a göre fazıdır. Ölçüm olasılıklarını etkilemez; ancak başka kapılarla birleşince girişim yaratarak sonucu değiştirir. Z, S, T kapıları yalnızca φ'yi değiştirir.",
           expert="β = e^{iφ} sin(θ/2). φ göreli fazdır; global faz e^{iγ}|ψ⟩ ise fiziksel değildir. Rz(λ) = diag(e^{−iλ/2}, e^{iλ/2}) φ'yi λ kadar artırır; S = Rz(π/2), T = Rz(π/4) (global faz dışında)."),
   en=dict(title="φ (phi) — phase angle", short="The arrow's turn around the equator (0°–360°): the phase.",
           basic="φ is the arrow turning around like a clock hand. That turn does not change the odds of 0 or 1 — yet the magic of quantum computing comes from it.",
           standard="φ is the phase of the |1⟩ part relative to |0⟩. It does not affect measurement odds, but combined with other gates it creates interference and changes the result. The Z, S and T gates change only φ.",
           expert="β = e^{iφ} sin(θ/2). φ is the relative phase; a global phase e^{iγ}|ψ⟩ is unphysical. Rz(λ) = diag(e^{−iλ/2}, e^{iλ/2}) increases φ by λ; S = Rz(π/2), T = Rz(π/4) up to global phase."))

_c("ket", related=("amplitude", "complex", "ket0", "ket1"), terms=("|ψ⟩", "ket", "dirac"),
   tr=dict(title="|ψ⟩ = α|0⟩ + β|1⟩", short="Kübitin durumunun yazılışı: iki sayı, iki “parça”.",
           basic="Bu satır bir tarif gibidir: “bu kadar 0, şu kadar 1”. Renkli sayılar (genlikler) her parçanın ne kadar ağır bastığını söyler.",
           standard="ψ (psi) kübitin durumunun adıdır. α ve β genliklerdir: |α|² 0 gelme, |β|² 1 gelme olasılığıdır. β bazen “i” içerir; bu, faz bilgisidir.",
           expert="Dirac gösterimi: |ψ⟩ ∈ ℂ², ⟨ψ|ψ⟩ = 1. Ekranda global faz atılmış (α ≥ 0 gerçel) kanonik biçim gösterilir. Hesaplama bazı {|0⟩, |1⟩}; genlikler ⟨0|ψ⟩, ⟨1|ψ⟩."),
   en=dict(title="|ψ⟩ = α|0⟩ + β|1⟩", short="How a qubit's state is written: two numbers, two “parts”.",
           basic="This line is like a recipe: “this much 0, that much 1”. The coloured numbers (amplitudes) say how strongly each part counts.",
           standard="ψ (psi) is the name of the qubit's state. α and β are amplitudes: |α|² is the chance of 0, |β|² the chance of 1. β sometimes contains “i”; that is phase information.",
           expert="Dirac notation: |ψ⟩ ∈ ℂ², ⟨ψ|ψ⟩ = 1. The screen shows the canonical form with global phase removed (α real, ≥ 0). Computational basis {|0⟩, |1⟩}; amplitudes ⟨0|ψ⟩, ⟨1|ψ⟩."))

_c("amplitude", related=("probability", "ket", "complex", "interference"), terms=("genlik", "olasılık genlik", "amplitude"),
   tr=dict(title="Genlik", short="Olasılığın “karekökü”: işareti ve fazı olan bir sayı.",
           basic="Genlik bir dalganın yüksekliği gibidir. Olasılığı bulmak için büyüklüğünün karesini alırız: 0.707'nin karesi ≈ 0.5, yani %50.",
           standard="Olasılıklar hep pozitiftir ama genlikler eksi ya da karmaşık olabilir. Bu yüzden genlikler birbirini güçlendirebilir ya da sönümleyebilir (girişim). Kuantum algoritmaları bunu kullanır.",
           expert="P(k) = |⟨k|ψ⟩|² (Born kuralı). Genlikler doğrusal toplanır: (α₁ + α₂), olasılıklar değil: |α₁ + α₂|² = |α₁|² + |α₂|² + 2Re(α₁*α₂). Son terim girişim terimidir."),
   en=dict(title="Amplitude", short="The “square root” of a probability: a number with a sign and a phase.",
           basic="An amplitude is like the height of a wave. To get the probability we square its size: 0.707 squared ≈ 0.5, i.e. 50%.",
           standard="Probabilities are always positive, but amplitudes can be negative or complex. That is why amplitudes can reinforce or cancel each other (interference). Quantum algorithms rely on this.",
           expert="P(k) = |⟨k|ψ⟩|² (Born rule). Amplitudes add linearly: (α₁ + α₂), probabilities do not: |α₁ + α₂|² = |α₁|² + |α₂|² + 2Re(α₁*α₂). The last term is the interference term."))

_c("complex", related=("amplitude", "phase", "phi"), terms=("karmaşık", "complex"),
   tr=dict(title="i — karmaşık sayı", short="i, karesi −1 olan sayıdır; burada bir dönüşü (90° faz) anlatır.",
           basic="i'yi “90 derece döndür” komutu gibi düşün. 0.707i, “0.707 büyüklüğünde, 90° dönmüş” demektir. Olasılık için yine yalnızca büyüklük önemlidir.",
           standard="Genlikler karmaşık sayılardır: a + bi. Büyüklüğü √(a² + b²) olasılığı, açısı fazı verir. 1, i, −1, −i sırasıyla 0°, 90°, 180°, 270° fazdır.",
           expert="z = |z|e^{iφ} (Euler: e^{iφ} = cosφ + i sinφ). Kuantum mekaniği ℂ üzerindedir çünkü sürekli zaman evrimi e^{−iHt} birimseldir ve göreli fazlar ölçülebilir girişim yaratır."),
   en=dict(title="i — complex number", short="i is the number whose square is −1; here it stands for a turn (90° phase).",
           basic="Think of i as the command “turn by 90 degrees”. 0.707i means “size 0.707, turned 90°”. For the probability only the size matters.",
           standard="Amplitudes are complex numbers: a + bi. The size √(a² + b²) gives the probability, the angle gives the phase. 1, i, −1, −i are phases of 0°, 90°, 180°, 270°.",
           expert="z = |z|e^{iφ} (Euler: e^{iφ} = cosφ + i sinφ). Quantum mechanics lives over ℂ because continuous time evolution e^{−iHt} is unitary and relative phases produce measurable interference."))

_c("probability", related=("amplitude", "measurement", "shots", "theta"), terms=("olasılık", "probabilit", "ihtimal", "odds"),
   tr=dict(title="Olasılık çubukları", short="Ölçünce 0 ve 1 gelme ihtimalleri.",
           basic="Mavi çubuk 0 gelme, turuncu çubuk 1 gelme ihtimali. İkisi toplanınca hep %100 eder. %50/%50 = tam bir yazı-tura.",
           standard="Çubuklar okun z yüksekliğinden hesaplanır: P(0) = (1 + z)/2. Ok yukarı çıktıkça mavi büyür, aşağı indikçe turuncu büyür. Faz (φ) çubukları değiştirmez.",
           expert="P(0) = |α|² = cos²(θ/2) = (1 + ⟨Z⟩)/2, P(1) = 1 − P(0). Projektif ölçüm {|0⟩⟨0|, |1⟩⟨1|} ile Born kuralı."),
   en=dict(title="Probability bars", short="The chances of getting 0 and 1 when measured.",
           basic="The blue bar is the chance of 0, the orange bar the chance of 1. Together they always make 100%. 50/50 is a fair coin toss.",
           standard="The bars come from the arrow's height z: P(0) = (1 + z)/2. As the arrow rises, blue grows; as it sinks, orange grows. Phase (φ) does not change the bars.",
           expert="P(0) = |α|² = cos²(θ/2) = (1 + ⟨Z⟩)/2, P(1) = 1 − P(0). Born rule for the projective measurement {|0⟩⟨0|, |1⟩⟨1|}."))

# --------------------------------------------------------------------------- big ideas
_c("superposition", related=("qubit", "H", "measurement", "amplitude"), action=("gate", "H"),
   terms=("süperpozisyon", "superposition"),
   tr=dict(title="Süperpozisyon", short="Kübitin ölçülene kadar 0 ve 1'in olasılıklarını birlikte taşıması.",
           basic="Dönen bir para düşün: havadayken hem yazı hem tura “olabilir”. Düştüğünde biri seçilir. Süperpozisyon, paranın havadaki hâlidir.",
           standard="Süperpozisyon “aynı anda hem 0 hem 1” demek değildir. Kübit, 0 ve 1 için genlikler taşır; ölçüm bunlardan birini olasılıklarıyla seçer. Asıl güç, genliklerin birbirini güçlendirip sönümleyebilmesidir.",
           expert="|ψ⟩ = α|0⟩ + β|1⟩, α, β ≠ 0. Süperpozisyon baza bağlıdır: |+⟩, Z bazında süperpozisyondur ama X bazında kesin bir durumdur. n kübit 2<sup>n</sup> genlik taşır."),
   en=dict(title="Superposition", short="A qubit carrying the odds of both 0 and 1 until it is measured.",
           basic="Think of a spinning coin: in the air it “could be” heads or tails. When it lands, one is chosen. Superposition is the coin in the air.",
           standard="Superposition does not mean “0 and 1 at the same time”. The qubit carries amplitudes for 0 and 1; a measurement picks one according to their odds. The real power is that amplitudes can reinforce or cancel each other.",
           expert="|ψ⟩ = α|0⟩ + β|1⟩ with α, β ≠ 0. Superposition is basis-dependent: |+⟩ is a superposition in the Z basis but a definite state in the X basis. n qubits carry 2<sup>n</sup> amplitudes."))

_c("measurement", related=("collapse", "probability", "shots", "histogram"), terms=("ölç", "measur"),
   tr=dict(title="Ölçüm", short="Kübite bakmak: sonuç her zaman 0 ya da 1'dir.",
           basic="Ölçmek, dönen parayı yakalayıp bakmaktır: yazı ya da tura görürsün, asla “ikisinin arası”nı göremezsin.",
           standard="Ölçüm rastgeledir; olasılıkları okun yeri belirler. Ölçümden sonra kübit sonuca “çöker”: ok o kutba atlar ve önceki süperpozisyon kaybolur. Tek ölçüm olasılığı göstermez — bunun için çok kez ölçülür.",
           expert="Z bazında projektif ölçüm: sonuç k olasılık |⟨k|ψ⟩|² ile, ardından |ψ⟩ → |k⟩. Ölçüm birimsel değildir ve geri alınamaz; bilgi (φ) kaybolur."),
   en=dict(title="Measurement", short="Looking at the qubit: the answer is always 0 or 1.",
           basic="Measuring is catching the spinning coin and looking: you see heads or tails, never “something in between”.",
           standard="A measurement is random; the arrow's position sets the odds. Afterwards the qubit “collapses” to the result: the arrow jumps to that pole and the superposition is gone. One measurement doesn't show the odds — for that we measure many times.",
           expert="Projective measurement in the Z basis: outcome k with probability |⟨k|ψ⟩|², then |ψ⟩ → |k⟩. Measurement is not unitary and cannot be undone; the information in φ is lost."))

_c("collapse", related=("measurement", "superposition"), terms=("çök", "collaps"),
   tr=dict(title="Çöküş", short="Ölçümden sonra kübitin sonuca kilitlenmesi.",
           basic="Para yere düştükten sonra artık dönmez; tura geldiyse tura kalır. Kübit de ölçülünce sonuca kilitlenir.",
           standard="Ölçüm 1 verdiyse kübit artık |1⟩'dir; hemen tekrar ölçersen yine 1 alırsın. Süperpozisyonu geri getirmek için yeni bir kapı (örneğin H) uygulamak gerekir.",
           expert="Lüders kuralı: |ψ⟩ → P_k|ψ⟩ / ‖P_k|ψ⟩‖. Aynı gözlenebilirin art arda ölçümü aynı sonucu verir (tekrarlanabilirlik)."),
   en=dict(title="Collapse", short="The qubit locking onto the result after a measurement.",
           basic="Once the coin has landed it stops spinning; tails stays tails. A qubit likewise locks onto the result once measured.",
           standard="If the measurement gave 1, the qubit is now |1⟩; measure again right away and you get 1 again. To get a superposition back you must apply a new gate (for example H).",
           expert="Lüders rule: |ψ⟩ → P_k|ψ⟩ / ‖P_k|ψ⟩‖. Repeating the same measurement immediately gives the same outcome (repeatability)."))

_c("shots", related=("histogram", "probability", "measurement"), terms=("1000", "shot", "çok kez", "many times"),
   tr=dict(title="Shot (tekrar)", short="Aynı kübiti yeniden hazırlayıp yeniden ölçmek.",
           basic="Bir paranın hileli olup olmadığını tek atışla anlayamazsın; 1000 kez atıp sayarsın. Kuantum bilgisayarlar da tam böyle çalışır.",
           standard="Gerçek kuantum bilgisayarlar bir devreyi yüzlerce ya da binlerce kez (shot) çalıştırır ve sonuçları sayar. “1000 kez ölç” senin kübitine dokunmaz: aynısından 1000 tane hazırlar.",
           expert="N shot'ta 0 sayısı Binom(N, p₀) dağılır; standart sapma √(N p₀(1−p₀)). p₀ = 0.5, N = 1000 için ±16 civarı sapma normaldir. Hata ~ 1/√N küçülür."),
   en=dict(title="Shots", short="Preparing the same qubit again and measuring it again.",
           basic="You can't tell whether a coin is fair from one toss; you toss it 1000 times and count. Quantum computers work exactly like that.",
           standard="Real quantum computers run a circuit hundreds or thousands of times (shots) and count the results. “Measure 1000 times” doesn't touch your qubit: it prepares 1000 copies of it.",
           expert="Over N shots the number of 0s is Binomial(N, p₀); its standard deviation is √(N p₀(1−p₀)). For p₀ = 0.5, N = 1000, a spread of about ±16 is normal. Error shrinks like 1/√N."))

_c("histogram", related=("shots", "probability"), terms=("histogram",),
   tr=dict(title="Histogram", short="Çok sayıda ölçümde kaç kez 0, kaç kez 1 geldiği.",
           basic="Sayım tablosu: 1000 atışta kaç yazı, kaç tura geldi. Çubuklar olasılık çubuklarına yakın çıkar ama tam aynı değil — şans payı.",
           standard="Histogram gerçek deney sonucudur, olasılık çubukları ise teoridir. Ölçüm sayısı arttıkça histogram teoriye yaklaşır.",
           expert="Göreli frekans f₀ = n₀/N, p₀'ın yansız tahminidir; büyük sayılar yasasıyla f₀ → p₀. Gerçek donanımda ayrıca okuma hatası (readout error) vardır."),
   en=dict(title="Histogram", short="How many 0s and 1s came up over many measurements.",
           basic="A tally: how many heads and tails in 1000 tosses. The bars come out close to the probability bars but not exactly — that's chance.",
           standard="The histogram is the experiment; the probability bars are the theory. The more measurements, the closer the histogram gets to the theory.",
           expert="The relative frequency f₀ = n₀/N is an unbiased estimator of p₀; by the law of large numbers f₀ → p₀. Real hardware also has readout error."))

_c("phase", related=("phi", "Z", "S", "T", "interference"), terms=("faz", "phase"),
   tr=dict(title="Faz", short="Olasılıkları değiştirmeyen ama sonucu değiştirebilen gizli açı.",
           basic="İki kişi aynı şarkıyı söylüyor: aynı anda başlarlarsa ses güçlenir, yarım vuruş kayarlarsa birbirini bastırabilirler. Faz, bu “kayma”dır.",
           standard="Faz tek başına ölçülemez — olasılıklar aynı kalır. Ama bir sonraki kapıda genlikler birleşirken faz, onların toplanıp toplanmayacağını belirler. Kuantum algoritmaları doğru cevabın fazını güçlendirir, yanlışlarınkini sönümler.",
           expert="Göreli faz e^{iφ}: |0⟩ + e^{iφ}|1⟩. H ile X bazına geçince P(0) = cos²(φ/2) olur — faz böylece ölçülebilir hâle gelir (Ramsey/girişim). Global faz hiçbir ölçümde görünmez."),
   en=dict(title="Phase", short="A hidden angle that leaves the odds alone but can change the outcome.",
           basic="Two people sing the same song: start together and the sound grows; drift half a beat apart and they can drown each other out. Phase is that “drift”.",
           standard="Phase cannot be measured on its own — the odds stay the same. But when amplitudes combine at the next gate, phase decides whether they add up or cancel. Quantum algorithms boost the phase of the right answer and cancel the wrong ones.",
           expert="Relative phase e^{iφ}: |0⟩ + e^{iφ}|1⟩. Switching to the X basis with H gives P(0) = cos²(φ/2) — the phase becomes measurable (Ramsey/interference). Global phase appears in no measurement."))

_c("interference", related=("phase", "amplitude", "H"), terms=("girişim", "interfer"),
   tr=dict(title="Girişim", short="Genliklerin birbirini güçlendirmesi ya da sönümlemesi.",
           basic="Suya iki taş at: dalgalar bazı yerlerde birleşip büyür, bazı yerlerde birbirini yok eder. Kuantum genlikler de böyle davranır.",
           standard="Dene: |0⟩'a H uygula (%50/%50), sonra bir H daha uygula: yeniden kesin |0⟩! İkinci H'de 1'e giden iki yolun genlikleri birbirini sıfırladı. Z arada olursa (H Z H) bu kez 0'a gidenler sıfırlanır ve kesin 1 çıkar.",
           expert="H·H = I. H|+⟩ = |0⟩: ⟨1|H|+⟩ = (1/√2)(1/√2) + (1/√2)(−1/√2) = 0 — yıkıcı girişim. HZH = X: faz kapısı, girişimin hangi çıkışta olacağını değiştirir."),
   en=dict(title="Interference", short="Amplitudes reinforcing or cancelling each other.",
           basic="Drop two stones into water: in some places the waves join and grow, in others they wipe each other out. Quantum amplitudes behave like that.",
           standard="Try it: apply H to |0⟩ (50/50), then another H: certainly |0⟩ again! In the second H the two paths leading to 1 cancelled. Put a Z in between (H Z H) and this time the paths to 0 cancel, so you always get 1.",
           expert="H·H = I. H|+⟩ = |0⟩: ⟨1|H|+⟩ = (1/√2)(1/√2) + (1/√2)(−1/√2) = 0 — destructive interference. HZH = X: a phase gate changes which output interferes."))

_c("gate", related=("X", "H", "Z", "bloch"), terms=("kapı", "gate"),
   tr=dict(title="Kuantum kapısı", short="Kübitin durumunu değiştiren işlem: küreyi döndürür.",
           basic="Kapı, oka verilen bir komuttur: “şu eksen etrafında şu kadar dön”. Kapılar sırayla uygulanır ve bir devre oluşturur.",
           standard="Her tek-kübit kapısı Bloch küresinin bir dönüşüdür. Kapılar geri alınabilir: her kapının tersi vardır (X'in tersi X'tir). Kapının dönme ekseni animasyonda mor çizgiyle gösterilir.",
           expert="Kapı birimsel matristir: U†U = I. Tek-kübit kapıları U = e^{iγ} Rₙ(θ) = e^{iγ} e^{−iθ n·σ⃗/2}. {H, T} kümesi, tek kübitte her dönüşe istenen doğrulukla yaklaşır (Solovay–Kitaev)."),
   en=dict(title="Quantum gate", short="An operation that changes the qubit's state: it turns the sphere.",
           basic="A gate is a command to the arrow: “turn this much around that axis”. Gates are applied one after another and form a circuit.",
           standard="Every single-qubit gate is a rotation of the Bloch sphere. Gates can be undone: every gate has an inverse (X is its own inverse). The rotation axis is drawn as a purple line during the animation.",
           expert="A gate is a unitary matrix: U†U = I. Single-qubit gates are U = e^{iγ} Rₙ(θ) = e^{iγ} e^{−iθ n·σ⃗/2}. {H, T} approximates every single-qubit rotation to any accuracy (Solovay–Kitaev)."))

_c("history", related=("gate", "measurement"), terms=("uygulananlar", "devre", "circuit", "applied"),
   tr=dict(title="Uygulananlar (devre)", short="Sırayla uyguladığın kapılar ve ölçümler.",
           basic="Bu satır yaptıklarının listesidir — bir yemek tarifinin adımları gibi. Sıra önemlidir: önce H sonra S ile önce S sonra H farklı sonuç verir.",
           standard="Kuantum programları bu tür kapı dizileridir; bunlara devre denir. “M→0” bir ölçümün 0 verdiğini gösterir. Modül 5'te devreleri sürükle-bırak ile kuracaksın.",
           expert="Devre, birimsellerin çarpımıdır: U = U_k ⋯ U₂ U₁ (sağdan sola uygulanır). Kapılar genelde değişmez: HS ≠ SH. Ölçüm devreyi birimsel olmayan biçimde keser."),
   en=dict(title="Applied (circuit)", short="The gates and measurements you applied, in order.",
           basic="This line lists what you did — like the steps of a recipe. Order matters: H then S gives a different result from S then H.",
           standard="Quantum programs are sequences of gates like this; they are called circuits. “M→0” means a measurement gave 0. In module 5 you'll build circuits by drag and drop.",
           expert="A circuit is a product of unitaries: U = U_k ⋯ U₂ U₁ (applied right to left). Gates generally don't commute: HS ≠ SH. A measurement breaks the circuit non-unitarily."))

# --------------------------------------------------------------------------- gates
for name, axis_tr, axis_en, tr_b, en_b, tr_s, en_s, ex in [
    ("X", "x ekseni etrafında 180°", "180° around the x axis",
     "Anahtarı çevirmek: 0 → 1, 1 → 0. Klasik bilgisayardaki DEĞİL (NOT) işleminin kuantum hâli.",
     "Flipping the switch: 0 → 1, 1 → 0. The quantum version of a classical NOT.",
     "X, kürenin kuzey ve güneyini yer değiştirir. Ekvatordaki |+⟩ ve |−⟩'ye dokunmaz (onlar x ekseninin üstündedir).",
     "X swaps the sphere's north and south. It leaves |+⟩ and |−⟩ on the equator alone (they sit on the x axis).",
     "X = [[0, 1], [1, 0]] = σₓ. X|0⟩ = |1⟩, X|1⟩ = |0⟩. Rx(π) = −iX."),
    ("Y", "y ekseni etrafında 180°", "180° around the y axis",
     "Hem anahtarı çevirir hem de gizli fazı ters yüz eder.",
     "Flips the switch and also turns the hidden phase over.",
     "Y de 0 ile 1'i değiştirir ama ek olarak faz katar: Y|0⟩ = i|1⟩. Kürede y ekseni etrafında yarım tur.",
     "Y also swaps 0 and 1 but adds a phase: Y|0⟩ = i|1⟩. Half a turn around the y axis.",
     "Y = [[0, −i], [i, 0]] = σ_y = iXZ. Ry(π) = −iY."),
    ("Z", "z ekseni etrafında 180°", "180° around the z axis",
     "Olasılıklara dokunmadan gizli fazı ters çevirir. Ölçümle farkı göremezsin — ama sonraki kapılar görür!",
     "Turns the hidden phase over without touching the odds. A measurement can't see the difference — later gates can!",
     "Z, |1⟩ parçasının işaretini değiştirir: |+⟩ → |−⟩. Kutuplardaki |0⟩ ve |1⟩ değişmez.",
     "Z flips the sign of the |1⟩ part: |+⟩ → |−⟩. |0⟩ and |1⟩ at the poles stay put.",
     "Z = [[1, 0], [0, −1]] = σ_z. Z = S² = T⁴. HZH = X."),
    ("H", "x ile z'nin ortasındaki eksen etrafında 180°", "180° around the axis halfway between x and z",
     "Süperpozisyon kapısı: kesin bir 0'ı tam bir yazı-turaya çevirir. İki kez uygularsan başa dönersin!",
     "The superposition gate: turns a certain 0 into a fair coin toss. Apply it twice and you are back!",
     "H, |0⟩'ı |+⟩'ya, |1⟩'i |−⟩'ye götürür; yani z ekseni ile x eksenini yer değiştirir. Kuantum algoritmalarının neredeyse hepsi H ile başlar.",
     "H takes |0⟩ to |+⟩ and |1⟩ to |−⟩, swapping the z and x axes. Nearly every quantum algorithm starts with H.",
     "H = (1/√2)[[1, 1], [1, −1]]. H² = I, HXH = Z, HZH = X. Eksen (x̂ + ẑ)/√2."),
    ("S", "z ekseni etrafında 90°", "90° around the z axis",
     "Ekvatordaki oku çeyrek tur döndürür. Olasılıklar aynı kalır.",
     "Turns the arrow a quarter turn around the equator. The odds stay the same.",
     "S fazı 90° artırır: |+⟩ → |+i⟩. İki S bir Z eder.",
     "S adds 90° of phase: |+⟩ → |+i⟩. Two S make one Z.",
     "S = [[1, 0], [0, i]] = √Z. S² = Z, S† = S³."),
    ("T", "z ekseni etrafında 45°", "45° around the z axis",
     "Oku sekizde bir tur döndürür — en ince ayar kapısı.",
     "Turns the arrow an eighth of a turn — the finest tuning gate.",
     "T fazı 45° artırır. İki T bir S, dört T bir Z eder. T kapısı evrensel kuantum hesaplama için gerekli “özel” kapıdır.",
     "T adds 45° of phase. Two T make one S, four make one Z. T is the “special” gate needed for universal quantum computing.",
     "T = [[1, 0], [0, e^{iπ/4}]] = √S. {H, S, CNOT} + T evrensel kapı kümesidir; T Clifford grubunun dışındadır."),
]:
    _c(name, related=("gate", "bloch", "phase" if name in "ZST" else "superposition" if name == "H" else "axes"),
       action=("gate", name), terms=("hadamard",) if name == "H" else (),
       tr=dict(title=f"{name} kapısı", short=f"{axis_tr}.", basic=tr_b, standard=tr_s + f" Kürede: {axis_tr}.", expert=ex),
       en=dict(title=f"{name} gate", short=f"{axis_en[0].upper() + axis_en[1:]}.", basic=en_b, standard=en_s + f" On the sphere: {axis_en}.",
               expert=ex.replace("Eksen", "Axis").replace("evrensel kapı kümesidir; T Clifford grubunun dışındadır",
                                                          "form a universal set; T lies outside the Clifford group")))


def card(cid: str, lang: str) -> dict:
    """The card of concept ``cid`` in ``lang`` (falls back to English)."""
    c = C[cid]
    return {**c.get(lang, c["en"]), "related": c["related"], "action": c["action"], "id": cid}


def find_by_term(word: str) -> str | None:
    """Concept whose term is a prefix of ``word`` (handles Turkish suffixes)."""
    w = word.strip().lower()
    best, best_len = None, 0
    for cid, c in C.items():
        for term in c["terms"] + [cid.lower()] if len(cid) > 1 else c["terms"]:
            t = term.strip().lower()
            if t and w.startswith(t) and len(t) > best_len:
                best, best_len = cid, len(t)
    return best


def ordered_ids() -> list[str]:
    return list(C)
