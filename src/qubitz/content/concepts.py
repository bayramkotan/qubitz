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

_c("history", related=("gate", "measurement", "circuit"), terms=("uygulananlar", "applied"),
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


# --------------------------------------------------------------------------- modules 2–7
def _x(cid, related, terms, tr, en, action=None):
    _c(cid, related=related, terms=terms, action=action,
       tr=dict(zip(("title", "short", "basic", "standard", "expert"), tr)),
       en=dict(zip(("title", "short", "basic", "standard", "expert"), en)))


_x("matvec", ("gate", "amplitude", "rotation"), ("matris", "vektör", "matrix", "vector"),
   ("Matris × vektör", "Kapıyı uygulamak = matrisi durum vektörüyle çarpmak.",
    "Kübit iki sayılık bir listedir. Kapı, bu listeyi yeni bir listeye çeviren bir tarif tablosudur: her yeni sayı, eski sayıların belirli oranlarda karışımıdır.",
    "Yeni α′, matrisin ilk satırıyla (α, β)'nın çarpımlarının toplamıdır; yeni β′ ikinci satırla. Modül 2'deki panel bunu satır satır gösterir.",
    "(U|ψ⟩)_i = Σ_j U_ij ψ_j. Birimsel U normu korur; sütunları ortonormaldir."),
   ("Matrix × vector", "Applying a gate = multiplying its matrix by the state vector.",
    "A qubit is a list of two numbers. A gate is a recipe table that turns that list into a new one: each new number is a mix of the old numbers in fixed proportions.",
    "The new α′ is the sum of products of the matrix's first row with (α, β); the new β′ uses the second row. The panel in module 2 shows this row by row.",
    "(U|ψ⟩)_i = Σ_j U_ij ψ_j. A unitary U preserves the norm; its columns are orthonormal."))
_x("rotation", ("gate", "theta", "phi"), ("rx", "ry", "rz", "dönme", "rotation"),
   ("Rx, Ry, Rz — dönme kapıları", "Oku istenen açı kadar bir eksen etrafında döndüren kapılar.",
    "X, Y, Z kapıları hep yarım tur döndürür. Rx, Ry, Rz ise ne kadar döneceğini sen seçersin — 10° da olur, 90° da.",
    "Ry(θ), |0⟩'ı θ açısı kadar güneye eğer; P(1) = sin²(θ/2). Rz yalnızca fazı değiştirir. X = Rx(180°) (global faz dışında).",
    "R_n(θ) = e^{−iθ n·σ/2} = cos(θ/2)I − i sin(θ/2)(n·σ). Her tek-kübit kapısı Rz·Ry·Rz biçiminde yazılabilir."),
   ("Rx, Ry, Rz — rotation gates", "Gates that turn the arrow by a chosen angle around an axis.",
    "X, Y and Z always make a half turn. With Rx, Ry and Rz you choose how far to turn — 10° or 90°, as you like.",
    "Ry(θ) tilts |0⟩ south by θ; P(1) = sin²(θ/2). Rz changes only the phase. X = Rx(180°) up to global phase.",
    "R_n(θ) = e^{−iθ n·σ/2} = cos(θ/2)I − i sin(θ/2)(n·σ). Every single-qubit gate can be written as Rz·Ry·Rz."))
_x("basis", ("measurement", "axes", "probability"), ("ölçüm ekseni", "baz", "basis", "measurement axis"),
   ("Ölçüm bazı (ekseni)", "Ölçümün hangi eksen boyunca yapıldığı: Z, X ya da Y.",
    "Bir şişeye yukarıdan ya da yandan bakmak gibi: neyi göreceğin nereden baktığına bağlı. Kübitin cevabı da hangi eksenden sorduğuna bağlıdır.",
    "Z bazında sonuç 0/1, X bazında +/−, Y bazında +i/−i. Ok bir eksenin ucundaysa o eksende sonuç kesindir, dik eksenlerde %50/%50.",
    "B bazında ölçüm: P(±) = (1 ± r·n̂)/2. Pratikte bazı değiştirmek için ölçümden önce döndürme uygulanır (X için H, Y için S†H)."),
   ("Measurement basis (axis)", "The axis a measurement is made along: Z, X or Y.",
    "Like looking at a bottle from the top or from the side: what you see depends on where you look from. A qubit's answer depends on which axis you ask along.",
    "In the Z basis the result is 0/1, in X +/−, in Y +i/−i. If the arrow sits at the end of an axis the result along that axis is certain; along perpendicular axes it is 50/50.",
    "Measuring along n̂: P(±) = (1 ± r·n̂)/2. In practice the basis is changed by a rotation before the measurement (H for X, S†H for Y)."))
_x("tensor", ("entanglement", "amplitude", "qubit"), ("iki kübit", "dört durum", "two qubits", "four states"),
   ("Çok kübit", "n kübit birlikte 2<sup>n</sup> durumun genliğini taşır.",
    "İki para düşün: birlikte dört sonuç var (YY, YT, TY, TT). İki kübit de dört durumun hepsini birden taşıyabilir.",
    "İki kübitin durumu dört genlikle yazılır: |00⟩, |01⟩, |10⟩, |11⟩. Her yeni kübit genlik sayısını ikiye katlar — kuantum bilgisayarların gücü buradan gelir.",
    "ℋ = (ℂ²)<sup>⊗n</sup>, boyut 2<sup>n</sup>. Çarpım durumları |a⟩⊗|b⟩ bu uzayın küçük bir parçasıdır; geri kalanı dolanıktır."),
   ("Many qubits", "n qubits together carry amplitudes for 2<sup>n</sup> states.",
    "Think of two coins: together there are four outcomes (HH, HT, TH, TT). Two qubits can carry all four at once.",
    "Two qubits are written with four amplitudes: |00⟩, |01⟩, |10⟩, |11⟩. Each extra qubit doubles the number of amplitudes — that is where a quantum computer's power comes from.",
    "ℋ = (ℂ²)<sup>⊗n</sup>, dimension 2<sup>n</sup>. Product states |a⟩⊗|b⟩ are a small part of this space; the rest is entangled."))
_x("cnot", ("entanglement", "gate", "bell"), ("cnot",),
   ("CNOT kapısı", "“Kontrol 1 ise hedefi çevir” — iki kübitlik kapı.",
    "Bir anahtar başka bir anahtarı kontrol ediyor: ilk lamba yanıyorsa ikinci lambanın düğmesine basılır.",
    "Kontrol |1⟩ ise hedefe X uygular, |0⟩ ise dokunmaz. Kontrol süperpozisyondaysa iki kübiti dolanık hâle getirir.",
    "CNOT = |0⟩⟨0|⊗I + |1⟩⟨1|⊗X. H ile birlikte {H, S, T, CNOT} evrensel kümedir."),
   ("CNOT gate", "“If the control is 1, flip the target” — a two-qubit gate.",
    "One switch controls another: if the first lamp is on, the second lamp's switch gets pressed.",
    "If the control is |1⟩ it applies X to the target; if |0⟩ it does nothing. With the control in superposition it entangles the two qubits.",
    "CNOT = |0⟩⟨0|⊗I + |1⟩⟨1|⊗X. Together with H, S, T it forms the universal set {H, S, T, CNOT}."))
_x("entanglement", ("bell", "cnot", "reduced", "tensor"), ("dolanık", "entangl", "ghz"),
   ("Dolanıklık", "İki kübitin tek tek değil, ancak birlikte tarif edilebilmesi.",
    "Sihirli iki zar düşün: ne kadar uzağa götürürsen götür, ikisi her atışta aynı sayıyı gösteriyor — ama hangi sayının geleceği önceden belli değil.",
    "Dolanık kübitlerin her birinin tek başına kesin bir durumu yoktur; bilgi aradaki ilişkidedir. Birini ölçmek diğerinin sonucunu anında belirler, ama mesaj göndermeye yaramaz.",
    "|ψ⟩ ≠ |a⟩⊗|b⟩ ise dolanık. Ölçüsü: kısmi izin entropisi S(ρ_A); Bell durumlarında 1 ebit. Bell eşitsizlikleri klasik gizli değişkenleri dışlar."),
   ("Entanglement", "Two qubits that can only be described together, not one by one.",
    "Imagine two magic dice: however far apart you take them, they show the same number on every throw — yet which number comes up is not decided in advance.",
    "Entangled qubits have no definite state of their own; the information is in their relationship. Measuring one instantly fixes the other's result, but it can't carry a message.",
    "Entangled if |ψ⟩ ≠ |a⟩⊗|b⟩. Measure: entropy of the partial trace S(ρ_A); 1 ebit for Bell states. Bell inequalities rule out classical hidden variables."))
_x("bell", ("entanglement", "cnot", "teleport"), ("bell",),
   ("Bell durumları", "İki kübitin en güçlü dolanık dört durumu.",
    "Her zaman aynı (00 ya da 11) veya her zaman zıt (01 ya da 10) sonuç veren dört özel kübit çifti.",
    "H ve CNOT ile kurulur: (|00⟩+|11⟩)/√2 en ünlüsüdür. Işınlanmanın ve kuantum iletişimin hammaddesidir.",
    "Φ± = (|00⟩ ± |11⟩)/√2, Ψ± = (|01⟩ ± |10⟩)/√2. Ortonormal baz; her biri 1 ebit dolanıklık taşır."),
   ("Bell states", "The four most strongly entangled states of two qubits.",
    "Four special qubit pairs that always give the same (00 or 11) or always opposite (01 or 10) results.",
    "Built with H and CNOT: (|00⟩+|11⟩)/√2 is the most famous. They are the raw material of teleportation and quantum communication.",
    "Φ± = (|00⟩ ± |11⟩)/√2, Ψ± = (|01⟩ ± |10⟩)/√2. An orthonormal basis; each carries 1 ebit of entanglement."))
_x("reduced", ("entanglement", "arrow", "decoherence"), ("tek başına", "on its own", "boyu 0", "length 0"),
   ("Kısalan ok", "Dolanık ya da gürültülü bir kübitin oku kısalır.",
    "Ok ne kadar kısaysa, kübit tek başına o kadar “kararsız”dır. Tam dolanık bir kübitin oku sıfırdır: tek başına bir yazı-turadan ibarettir.",
    "Bir kübitin oku yalnızca o kübite bakıldığında ne görüleceğini gösterir. Dolanıklık ya da çevreyle etkileşim (gürültü) bilgiyi başka yere taşıyınca ok kısalır.",
    "ρ_A = Tr_B ρ, r = Tr(ρ_A σ). |r| = 1 saf, |r| < 1 karışık; saflık Tr ρ² = (1 + |r|²)/2."),
   ("The shrinking arrow", "An entangled or noisy qubit's arrow gets shorter.",
    "The shorter the arrow, the more “undecided” the qubit is on its own. A fully entangled qubit's arrow is zero: on its own it is just a coin toss.",
    "A qubit's arrow shows only what you would see looking at that qubit alone. When entanglement or contact with the surroundings (noise) moves the information elsewhere, the arrow shrinks.",
    "ρ_A = Tr_B ρ, r = Tr(ρ_A σ). |r| = 1 pure, |r| < 1 mixed; purity Tr ρ² = (1 + |r|²)/2."))
_x("circuit", ("gate", "cnot", "history"), ("devre", "circuit"),
   ("Kuantum devresi", "Kübitler (yatay çizgiler) üzerinde soldan sağa sıralanmış kapılar.",
    "Bir müzik notası gibi: her çizgi bir çalgı (kübit), soldan sağa okunur, kutular çalınacak notalar (kapılar).",
    "Devreler kuantum programlarının dilidir. Aynı sütundaki kapılar aynı anda uygulanabilir; sütun sayısı devrenin derinliğidir. Sonda genellikle ölçüm vardır.",
    "Devre = U_d⋯U_1, her katman tensör çarpımı ya da iki-kübit kapılardan oluşur. Derinlik ve kapı sayısı, gürültülü donanımda çalışabilirliği belirler."),
   ("Quantum circuit", "Gates arranged left to right on qubits (horizontal lines).",
    "Like a music score: each line is an instrument (qubit), read left to right, the boxes are the notes to play (gates).",
    "Circuits are the language of quantum programs. Gates in the same column can run at the same time; the number of columns is the circuit's depth. Usually it ends with a measurement.",
    "Circuit = U_d⋯U_1, each layer a tensor product of single-qubit gates or two-qubit gates. Depth and gate count decide whether it can run on noisy hardware."))
_x("oracle", ("deutsch", "grover", "phase"), ("oracle", "kara kutu", "black box"),
   ("Oracle (kara kutu)", "İçini görmeden soru sorabildiğimiz bir fonksiyon.",
    "Bir kilitli kutu düşün: içine bir sayı atıyorsun, evet/hayır cevabı çıkıyor. Algoritmanın amacı kutuyu olabildiğince az kez kullanmak.",
    "Kuantum oracle, girdiye göre bir kübitin fazını ya da değerini değiştirir. Süperpozisyondaki bir girişle tek çağrı bütün girişleri birden “sorar”.",
    "U_f|x⟩|y⟩ = |x⟩|y ⊕ f(x)⟩; |y⟩ = |−⟩ ise faz oracle'ı: (−1)^{f(x)}|x⟩. Sorgu karmaşıklığı oracle çağrı sayısıyla ölçülür."),
   ("Oracle (black box)", "A function we can ask without seeing inside.",
    "Think of a locked box: you drop in a number and a yes/no answer comes out. The algorithm's goal is to use the box as few times as possible.",
    "A quantum oracle changes a qubit's phase or value depending on the input. With an input in superposition, one call “asks” all inputs at once.",
    "U_f|x⟩|y⟩ = |x⟩|y ⊕ f(x)⟩; with |y⟩ = |−⟩ it is a phase oracle: (−1)^{f(x)}|x⟩. Query complexity counts oracle calls."))
_x("deutsch", ("oracle", "interference", "superposition"), ("deutsch", "sabit", "dengeli", "constant", "balanced"),
   ("Deutsch algoritması", "Bir fonksiyonun sabit mi dengeli mi olduğunu tek sorguda bulur.",
    "Bir paranın iki yüzü aynı mı farklı mı? Klasik olarak iki yüzüne de bakmalısın. Kuantum yöntem tek bakışta söyler.",
    "Süperpozisyondaki girişle oracle bir kez çağrılır; f(x) = 1 olan girişlerin işareti döner; son H işaretleri girişime sokar ve cevap birinci kübitte okunur.",
    "Sonuç |f(0) ⊕ f(1)⟩. Deutsch–Jozsa genellemesi n bit için 1 sorgu ister; klasik deterministik algoritma 2^{n−1}+1."),
   ("Deutsch's algorithm", "Finds out whether a function is constant or balanced with one query.",
    "Are the two faces of a coin the same or different? Classically you must look at both faces. The quantum way tells you in one look.",
    "The oracle is called once with the input in superposition; inputs with f(x) = 1 get their sign flipped; the final H makes the signs interfere and the answer is read on the first qubit.",
    "Outcome |f(0) ⊕ f(1)⟩. The Deutsch–Jozsa generalisation needs 1 query for n bits; a deterministic classical algorithm needs 2^{n−1}+1."))
_x("grover", ("oracle", "amplitude", "interference"), ("grover", "ortalama", "mean"),
   ("Grover araması", "Sırasız bir listede aranan kaydı yaklaşık √N adımda bulur.",
    "Telefon rehberinde numaradan isim bulmak: klasik olarak tek tek bakarsın. Grover her adımda doğru cevabın “sesini” biraz daha açar.",
    "Oracle aranan kaydın genliğini eksiye çevirir; ortalama etrafında yansıtma onu büyütür. Birkaç tekrar sonra ölçüm neredeyse kesin olarak doğru kaydı verir.",
    "G = (2|s⟩⟨s| − I)·O; her uygulama 2θ döndürür (sin θ = 1/√N). En iyi tekrar ≈ ⌊(π/4)√N⌋. Karesel hızlanma optimaldir (BBBV)."),
   ("Grover search", "Finds the marked item in an unsorted list in about √N steps.",
    "Finding a name from a phone number in a phone book: classically you look one by one. Grover turns up the “volume” of the right answer a little at each step.",
    "The oracle makes the marked item's amplitude negative; the reflection about the mean makes it bigger. After a few rounds a measurement gives the right item almost surely.",
    "G = (2|s⟩⟨s| − I)·O; each application rotates by 2θ (sin θ = 1/√N). Best count ≈ ⌊(π/4)√N⌋. The quadratic speed-up is optimal (BBBV)."))
_x("teleport", ("bell", "entanglement", "measurement"), ("ışınlan", "teleport"),
   ("Kuantum ışınlanma", "Bir kübitin durumunu, dolanık çift + 2 klasik bit ile başka bir kübite aktarmak.",
    "Kübit uçmaz, yalnızca “durumu” aktarılır: Alice'teki bozulur, Bob'daki aynı hâle gelir. Işıktan hızlı değildir, çünkü Bob iki biti normal yoldan beklemek zorundadır.",
    "Alice, göndereceği kübiti ve dolanık çiftin kendi yarısını birlikte ölçer, iki bit elde eder. Bob bu bitlere göre X ve/veya Z uygular ve durum onda belirir.",
    "|ψ⟩_A|Φ⁺⟩_{A′B} = ½Σ_{ab}|β_{ab}⟩_{AA′}⊗X^bZ^a|ψ⟩_B. Klonlamama ve nedensellik korunur."),
   ("Quantum teleportation", "Moving a qubit's state to another qubit with an entangled pair + 2 classical bits.",
    "The qubit doesn't fly; only its “state” moves: Alice's copy is destroyed and Bob's becomes the same. It isn't faster than light, because Bob must wait for two bits sent the ordinary way.",
    "Alice measures the qubit to send together with her half of the entangled pair and gets two bits. Bob applies X and/or Z according to them and the state appears on his qubit.",
    "|ψ⟩_A|Φ⁺⟩_{A′B} = ½Σ_{ab}|β_{ab}⟩_{AA′}⊗X^bZ^a|ψ⟩_B. No-cloning and causality are respected."))
_x("decoherence", ("t1", "t2", "reduced"), ("dekoherans", "decoherence", "kuantum hata", "hata düzeltme", "quantum error", "error correction"),
   ("Dekoherans", "Kübitin çevresiyle etkileşip kuantum bilgisini kaybetmesi.",
    "Sıcak bir çayın zamanla soğuması gibi: kübit de kendi hâlinde bırakılınca “özelliğini” yavaş yavaş kaybeder.",
    "Gürültü okun boyunu kısaltır. Bu yüzden algoritmalar kısa sürmeli ya da kuantum hata düzeltme ile korunmalıdır.",
    "Açık sistem dinamiği: Lindblad denklemi. Genlik sönümü (T1) ve faz sönümü (T2) en yaygın kanallardır."),
   ("Decoherence", "A qubit losing its quantum information by interacting with its surroundings.",
    "Like a hot cup of tea cooling down: left alone, a qubit slowly loses its “special” quality.",
    "Noise shortens the arrow. That is why algorithms must be short or protected by quantum error correction.",
    "Open-system dynamics: the Lindblad equation. Amplitude damping (T1) and dephasing (T2) are the most common channels."))
_x("t1", ("decoherence", "t2", "ket0"), ("t1", "enerji kaybı", "energy loss"),
   ("T1 — enerji kaybı süresi", "|1⟩'deki kübitin |0⟩'a düşme süresi.",
    "Havaya atılan topun yere düşmesi gibi: |1⟩ yüksek enerjidir, kübit zamanla dinlenip |0⟩'a iner.",
    "T1 kadar sürede |1⟩'de kalma olasılığı %37'ye düşer. Kürede ok kuzey kutbuna doğru kayar.",
    "Genlik sönümü kanalı: K₀ = [[1,0],[0,√(1−γ)]], K₁ = [[0,√γ],[0,0]], γ = 1 − e^{−t/T1}."),
   ("T1 — energy relaxation time", "How long a qubit in |1⟩ takes to fall to |0⟩.",
    "Like a ball thrown in the air falling down: |1⟩ is the high-energy state, and the qubit relaxes down to |0⟩ over time.",
    "After a time T1 the chance of still being in |1⟩ drops to 37%. On the sphere the arrow slides towards the north pole.",
    "Amplitude-damping channel: K₀ = [[1,0],[0,√(1−γ)]], K₁ = [[0,√γ],[0,0]], γ = 1 − e^{−t/T1}."))
_x("t2", ("decoherence", "t1", "phase"), ("t2", "faz kaybı", "phase loss"),
   ("T2 — faz kaybı süresi", "Fazın (ekvatordaki yönün) bulanıklaşma süresi.",
    "Bir koroda herkes aynı ritimde başlar ama zamanla kayarlar; bir süre sonra birlikte söyledikleri anlaşılmaz olur. Faz kaybı budur.",
    "x ve y bileşenleri e^{−t/T2} ile söner. T2 en fazla 2·T1 olabilir. Kuantum algoritmaları fazla çalıştığı için en önemli süredir.",
    "1/T2 = 1/(2T1) + 1/T_φ. Faz sönümü: ρ₀₁ → ρ₀₁e^{−t/T2}. Spin yankısı ile yavaş gürültü kısmen geri alınabilir (T2* → T2)."),
   ("T2 — dephasing time", "How long it takes the phase (the direction on the equator) to blur.",
    "A choir starts in the same rhythm but drifts apart over time; after a while their song together is a blur. That is dephasing.",
    "The x and y components fade as e^{−t/T2}. T2 can be at most 2·T1. Since quantum algorithms work with phase, it is the most important time.",
    "1/T2 = 1/(2T1) + 1/T_φ. Dephasing: ρ₀₁ → ρ₀₁e^{−t/T2}. A spin echo partly undoes slow noise (T2* → T2)."))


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
