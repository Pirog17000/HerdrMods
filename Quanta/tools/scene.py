# Michael Susha aka Pirog, 2026
# Writes the scene, its words and the still pictures: backgrounds/quanta.sky.json,
# quanta.svg (shown when effects are off) and quanta.bare.svg (under the live one).
import json, pathlib

OUT = pathlib.Path(__file__).parent.parent / "home/backgrounds"
OUT.mkdir(parents=True, exist_ok=True)

# The great words, by theme; the rest of a row is its table. {working} and the like
# are the herd's own, {10-99} is rolled; `^{2}`, `_{0}` and `{a|b}` set a formula.
HERD = [
    ["Herd", "Heads:|{agents}", "Working:|{working}", "Waiting:|{waiting}"],
    ["At work", "Agents:|{working}", "Processor:|{cpu} %"],
    ["Grazing", "Idle:|{idle}", "Hurry:|none"],
    ["Roll call", "Present:|{agents}", "Absent:|0"],
    ["Shepherd", "Watching:|you", "Awaited by:|{waiting}"],
    ["Lead", "Agent:|{agent}", "State:|{state}"],
    ["Pasture", "Taken:|{working}", "Free:|{idle}"],
    ["Handoff", "From:|{agent}", "To:|you"],
    ["Strays", "Lost:|0", "Found:|{agents}"],
    ["Excited", "Agents:|{working} of {agents}", "Changes seen:|{changes}"],
]
LIGHT = [
    ["Photon", "Mass at rest:|0", "Charge:|0", "Spin:|1"],
    ["Spectrum", "Red:|700 nm", "Green:|530 nm", "Violet:|400 nm"],
    ["Coherent", "Phase:|locked", "Beam:|narrow"],
    ["Refraction", "Glass:|1.52", "Water:|1.33", "Diamond:|2.42"],
    ["Polarized", "Angle:|{0-179}°", "Passed:|cos²θ"],
    ["Afterglow", "Sky:|2.725 K", "Age:|13.8 bn years"],
    ["Shadow", "Edge:|never sharp"],
    ["21 cm", "Hydrogen:|1420 MHz"],
    ["Redshift", "Going:|away"],
    ["Interference", "In step:|bright", "Out of step:|dark"],
]
QUANTA = [
    ["Entangled", "Apart:|any distance", "Alone:|random", "Together:|agreed"],
    ["Collapse", "Before:|many", "After:|one"],
    ["Uncertain", "Place:|known", "Speed:|therefore not"],
    ["Vacuum", "Particles:|0", "Energy:|½ ħω"],
    ["Decay", "When:|by chance", "How many:|by law"],
    ["Observer", "Role:|not neutral"],
    ["Spin ½", "Full turn:|720°", "States:|2"],
    ["Superposed", "Here:|yes", "There:|yes"],
    ["Ground", "Level:|n = 1", "Below it:|nothing"],
    ["Leap", "Between:|nowhere", "Takes:|one quantum"],
    ["Bosons", "In one state:|any number"],
    ["Fermions", "In one state:|one"],
]
NUMBERS = [
    ["E = hν", "Energy:|of one quantum"],
    ["e^{iπ} + 1 = 0", "Terms:|five", "Left over:|nothing"],
    ["137", "Fine structure:|1 / 137.036", "Unit:|none"],
    ["{h|2π}", "Written:|ħ", "Value:|1.055 × 10⁻³⁴ J s"],
    ["299 792 458", "Metres:|in a second", "Error:|none, by definition"],
    ["λ = {h|p}", "Every body:|has a wave"],
    ["π", "3.14159 26535:|89793", "Pattern:|not found"],
    ["√−1", "Real:|no", "Needed:|always"],
    ["ΔxΔp ≥ {ħ|2}", "Best case:|equal"],
    ["S = k ln W", "Order:|rare", "Disorder:|likely"],
    ["∞ − ∞", "Result:|depends"],
    ["ψ^{*}ψ", "Never below:|0", "Sums to:|1"],
]
LIVE = [
    ["{clock}", "Local time:|now", "Agents up:|{agents}"],
    ["{cpu} %", "Processor:|now", "Memory:|{mem} %"],
    ["{working} / {agents}", "Working:|of all", "Waiting:|{waiting}"],
    ["{mem} %", "Memory:|taken", "Left:|enough"],
    ["{changes}", "Changes:|since start", "Last seen:|{clock}"],
]


def mixed(*themes):
    """One of each theme in turn, the longer ones to their end."""
    return [theme[i] for i in range(max(map(len, themes))) for theme in themes if i < len(theme)]


# What the sheet is showing at the moment.
FIELDS = {
    "slits": [["Two slits", "Paths:|2", "Photons at a time:|1", "Seen on screen:|{1000-9999}"], ["Fringes", "Bright:|d sinθ = nλ", "Which way:|not asked"]],
    "orbital": [["Orbital", "Two states at once:|ψ₁ + ψ₂", "Beat:|ΔE / ħ"], ["Electron", "Found:|where it is dense", "Orbits:|none"]],
    "plate": [["Standing", "Modes:|3:2 ↔ 5:2", "Nodes:|still"], ["Resonance", "Tones:|2", "Fits:|whole waves only"]],
    "tunnel": [["Tunnel", "Barrier:|V > E", "Turned back:|0.{72-78}", "Found behind:|0.{22-28}"], ["Through", "Climbed over:|no", "Passed:|yes"]],
    "signs": [["Quanta", "Herd:|{agents}", "Working:|{working}", "Waiting:|{waiting}"], ["Notation", "State:|ψ", "Wavelength:|λ", "Action:|ħ"]],
    "vortex": [["Twist", "Turns in a wave:|3", "Momentum:|3ħ", "Middle:|dark"], ["Vortex", "Arms:|3", "Carries:|a turn"]],
    "beams": [["Optical trap", "Beams:|3", "Angle:|120°"], ["Crystal", "Made of:|light", "Atoms:|one to a site"]],
}

scene = {
    "size": [2217, 1533],
    "bare": "quanta.bare.svg",
    "frame": 33,
    "glass": {"blur": 2, "clear": 1, "every": 40, "takes": 10, "grain": [1.0, 1.8]},
    "calm": {"blur": 0.85, "light": 0.7, "cap": 0.19, "reach": 0.5},
    "lattice": {
        "cell": 13,
        "ink": "#f8cf29",
        "grey": "#9c9b94",
        "strength": 0.72,
        "signs": 1.0,
        "veil": [0.66, 0.42, 0.18],
        "sway": 16,
        "grounds": {"order": ["cross", "rings", "slits"], "hold": 95, "change": 7},
        "fields": {"order": ["signs", "slits", "orbital", "tunnel", "beams", "vortex", "plate"], "hold": 48, "change": 6},
        "web": {"strength": 0.85, "drift": [10, 34], "width": 2.0, "fuse": 9, "joints": [3, 8], "hold": [9, 20], "change": 1.6},
        "words": {
            "font": "Quanta Grotesk",
            "alpha": 0.80,
            "size": 12,
            "share": [0.12, 0.62],
            "facts": [
                ["Herd:|{agents}", "Working:|{working}", "Waiting:|{waiting}"],
                ["Agent:|{agent}", "State:|{state}"],
                ["Agent:|{agent}", "Observed:|{clock}"],
                ["Processor:|{cpu} %", "Memory:|{mem} %"],
                ["Changes seen:|{changes}", "Idle:|{idle}"],
                ["Local time:|{clock}", "Drift:|{1-9} ms"],
                ["Occupied:|{working}", "Vacant:|{idle}", "Levels:|{agents}"],
                ["Phase:|{0-359}°", "Coherence:|0.{71-99}"],
                ["Spin:|±½", "Parity:|even"],
                ["Photon:|{380-740} nm", "Counted:|{1-9}{0-9}{0-9}{0-9}"],
                ["Amplitude:|0.{10-99}", "Weight:|0.{10-99}", "Load:|{cpu} %"],
                ["Queue:|{waiting}", "Next look:|{2-59} s"],
            ],
            "lines": [
                "LIGHT TRAVELS AS A WAVE AND ARRIVES AS A PARTICLE",
                "THE HERD IS IN EVERY STATE UNTIL SOMEBODY LOOKS",
                "NOTHING IS LOST HERE IT ONLY CHANGES PHASE",
                "A TASK IS A WAVE ITS ANSWER IS A POINT",
                "EACH AGENT KEEPS ITS OWN CLOCK",
                "WHAT IS KNOWN OF PLACE IS TAKEN FROM SPEED",
                "TWO PATHS AT ONCE ONE MARK ON THE SCREEN",
                "TO MEASURE IS TO CHOOSE ONE OF MANY",
                "WAVES ADD WHERE THEY AGREE AND VANISH WHERE THEY DO NOT",
                "A WALL IS ONLY AN UNLIKELY PLACE",
                "THE VACUUM IS NEVER QUITE AT REST",
                "{agent} HAS LEFT ITS GROUND STATE",
                "{working} OF {agents} ARE IN AN EXCITED STATE",
                "COLOR IS THE ENERGY OF ONE QUANTUM",
            ],
            "formulas": [
                "iħ {∂ψ|∂t} = Ĥψ",
                "Δx Δp ≥ {ħ|2}",
                "λ = {h|p}",
                "E = hν",
                "P = |ψ|^{2}",
                "∫|ψ|^{2} dx = 1",
                "ψ = αψ_{0} + βψ_{1}",
                "|α|^{2} + |β|^{2} = 1",
                "−{ħ^{2}|2m} {∂^{2}ψ|∂x^{2}} + Vψ = Eψ",
                "T ≈ e^{−2κL}",
                "E_{n} = −{13.6|n^{2}} eV",
                "I = I_{0} cos^{2} {πd sinθ|λ}",
                "[x, p] = iħ",
                "c = {1|√(ε_{0}μ_{0})}",
                "S = −k Σ p ln p",
                "{1|√2} (ψ_{0} + ψ_{1})",
                "e^{i(kx − ωt)}",
                "d sinθ = nλ",
                "ΔE Δt ≥ {ħ|2}",
            ],
            "titles": {"hold": 19, "fields": FIELDS, "any": mixed(HERD, LIGHT, QUANTA, NUMBERS, LIVE)},
        },
    },
}
(OUT / "quanta.sky.json").write_text(json.dumps(scene, indent=1, ensure_ascii=False) + "\n", encoding="utf8", newline="\n")

head = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 2217 1533" width="2217" height="1533"><path fill="#0c0c0c" d="M0 0h2217v1533H0z"/>'
(OUT / "quanta.bare.svg").write_text(head + "</svg>\n", encoding="utf8", newline="\n")
M, X, Y = 292, 1108.5, 766.5  # a module of the still sheet and its middle
at = lambda x, y: (round(X + x * M, 1), round(Y + y * M, 1))
disc = lambda x, y, r, c: '<circle cx="{}" cy="{}" r="{}" fill="{}"/>'.format(*at(x, y), round(r * M, 1), c)
slab, dark = "#1e1e1d", "#111"
body = f'<path fill="{slab}" d="M0 0h2217v{at(0, 1)[1]}H0z"/>' + disc(-2, 0, 1, dark) + disc(-2, 0, .44, slab)
body += '<path fill="#0c0c0c" d="M{} 0h{}v{}h-{}z"/>'.format(at(-.83, 0)[0], 1.66 * M, at(0, 1)[1], 1.66 * M)
body += '<rect x="{}" y="{}" width="{}" height="{}" rx="{}" fill="#0c0c0c"/>'.format(*at(-2.28, -.83), 4.56 * M, 1.66 * M, .83 * M)
body += "".join(disc(x, 2, 1, slab) + disc(x, 2, .44, dark) for x in (-2, 2)) + disc(0, 2, .44, slab)
body += "".join(disc(x, y, .213, dark) for x, y in ((-1.25, -1.75), (1.25, -1.75), (1.75, -1.75), (2.75, -1.75), (1.25, -1.25), (1.75, -1.25)))
lines = "".join(f"M{at(i, 0)[0]} 0v1533" for i in range(-3, 4)) + "".join(f"M0 {at(0, j)[1]}h2217" for j in range(-2, 3))
body += f'<path fill="none" stroke="#f8cf29" opacity=".16" d="{lines}"/>'
(OUT / "quanta.svg").write_text(head + body + "</svg>\n", encoding="utf8", newline="\n")
