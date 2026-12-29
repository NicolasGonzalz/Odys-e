"""La fiche de mouvement de chaque espèce : allures, port de tête, caractère.

`marche`, `trot`, `course` : secondes par foulée, course du pied posé (hauteurs de hanche), part du temps posé, hauteur du pied.
`encolure` : part de cou_1, cou_2 et tete quand il baisse le museau. `guet` : de combien il relève l'encolure.
`flanc` : hauteur du milieu du corps une fois couché sur le côté (hauteurs de hanche).
"""
from oiseau import Oiseau
from quadrupede import Quadrupede

DEER = dict(marche=(1.05, 0.74, 0.62, 0.13), trot=(0.62, 0.82, 0.42, 0.26), course=(0.50, 1.25, 0.25, 0.34), encolure=(74, 30, -44), guet=9, broute=True, queue=8,
            course_tete=18, trot_tete=4, galop=1.15, queue_course=62, flanc=0.21, plonge=1)
DOG = dict(marche=(0.86, 0.78, 0.60, 0.13), trot=(0.50, 0.92, 0.42, 0.20), course=(0.42, 1.38, 0.24, 0.26), encolure=(62, 20, -45), guet=12, menace=24, attaque="morsure", course_tete=20,
           trot_tete=14, galop=1.25, queue_course=26, haletant=12, flanc=0.23, plonge=4)
SMALL = dict(bondit=True, se_dresse=True, broute=True, encolure=(46, 24, -14), guet=6, course_tete=10, plonge=2)

# Une variante reprend le modèle et les mouvements d'une autre espèce, avec d'autres teintes (matière -> couleur linéaire).
WHITE = (0.80, 0.83, 0.88)
VARIANTES = {
    "lapin_blanc": ("lapin", {"pelage": WHITE, "pelage_sombre": (0.60, 0.64, 0.70), "pelage_clair": (0.90, 0.92, 0.95)}),
    "loup_blanc": ("loup", {"pelage": (0.62, 0.66, 0.72), "pelage_sombre": (0.36, 0.40, 0.47), "pelage_clair": (0.84, 0.86, 0.90)}),
}

ESPECES = {
    "cerf": ("CE", Quadrupede, {**DEER, "attaque": "bois", "tete_morte": 13}),
    "biche": ("BI", Quadrupede, {**DEER, "attaque": "ruade"}),
    "sanglier": ("SA", Quadrupede, dict(marche=(0.80, 0.70, 0.62, 0.12), trot=(0.44, 0.84, 0.42, 0.20), course=(0.38, 1.20, 0.27, 0.26), encolure=(40, 18, 6), guet=4, menace=10, broute=True, queue=16,
                                        attaque="boutoir", course_tete=8, trot_tete=3, galop=0.8, queue_course=40, flanc=0.36, plonge=6)),
    "chien": ("CH", Quadrupede, {**DOG, "queue": 14}),
    "loup": ("LO", Quadrupede, {**DOG, "hurle": True}),
    "loup_gaia": ("LG", Quadrupede, {**DOG, "hurle": True, "menace": 28, "flanc": 0.36}),
    "lapin": ("LA", Quadrupede, {**SMALL, "marche": (0.62, 1.0, 0.34, 0.30), "trot": (0.40, 1.5, 0.28, 0.40), "course": (0.27, 1.9, 0.22, 0.46), "flanc": 0.62}),
    "ecureuil": ("EC", Quadrupede, {**SMALL, "marche": (0.50, 1.1, 0.34, 0.32), "trot": (0.32, 1.5, 0.28, 0.40), "course": (0.23, 1.9, 0.22, 0.46), "flanc": 0.55, "queue_bond": 26, "queue": 4}),
    "corbeau": ("CO", Oiseau, dict(battement=0.34, ampleur=36, vitesse=9.0, penche=15, flanc=0.66)),
    "aigle": ("AI", Oiseau, dict(battement=0.62, ampleur=34, vitesse=12.0, penche=13, flanc=0.66)),
}
