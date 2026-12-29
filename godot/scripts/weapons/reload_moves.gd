class_name ReloadMoves
## Les gestes de rechargement, en images clés de 0 (début) à 1 (fin) ; le serveur donne la durée.
##
## `gun` : [instant, déplacement de l'arme (m, repère de la vue), rotation (°)].
## `left` : [instant, repère, décalage (m), rotation (°)], dans la vue, en miroir (x vers la gauche). Repère : un point de
##   l'arme (WeaponRig.anchor), « rest » (là où elle tient l'arme) ou « pocket » (hors de la vue).
## `holds` : [jusqu'à quel instant, main (PALM ou une prise de FISTS), ce qu'elle porte ou « », où dans la main (m)].
## `parts` : pièce de WeaponRig -> [instant, valeur].
## `sounds` et `events` : [instant, nom] ; un événement est une méthode de WeaponRig.

const REST := "rest"
const POCKET := "pocket"
const POCKET_AT := Vector3(0.24, -0.58, -0.30)
const NONE := Vector3.ZERO
const PALM := GripPose.PALM

## Le poing autour d'une corde en travers, ou d'une flèche couchée devant soi : le poignet vient de l'arrière, de la gauche.
static var FISTS := {
	"across": Basis(Vector3(0.0, 0.98, -0.2), Vector3(-1.0, 0.0, 0.0), Vector3(0.0, 0.2, 0.98)).orthonormalized(),
	"along": Basis(Vector3(0.6, 0.8, 0.0), Vector3(0.0, 0.0, 1.0), Vector3(0.8, -0.6, 0.0)),
}

## Le barillet bascule, l'arme pointe en l'air et se vide ; couchée sur le flanc, on y glisse les balles, trois par trois.
const PISTOL_ROUNDS := "munitions/munitions_pistolet"
const PISTOL_SIDE := Vector3(-0.16, 0.05, -0.03)
const PISTOL_SIDE_DEG := Vector3(10, 14, -52)
const PISTOL := {
	"gun": [[0.0, NONE, NONE], [0.10, Vector3(-0.10, 0.03, 0.0), Vector3(34, 10, 8)], [0.17, Vector3(-0.12, 0.05, 0.0), Vector3(72, 6, 6)],
		[0.24, Vector3(-0.12, 0.07, 0.0), Vector3(72, 6, 6)], [0.35, PISTOL_SIDE, PISTOL_SIDE_DEG], [0.80, PISTOL_SIDE, PISTOL_SIDE_DEG],
		[0.87, Vector3(-0.08, 0.05, 0.0), Vector3(14, 4, 14)], [1.0, NONE, NONE]],
	"left": [[0.25, POCKET, NONE, NONE], [0.39, "drum", Vector3(0.02, 0.02, 0.13), Vector3(-10, 10, 0)],
		[0.45, "drum", Vector3(0.0, 0.0, 0.085), Vector3(-24, 6, 0)], [0.56, POCKET, NONE, NONE],
		[0.67, "drum", Vector3(0.02, 0.02, 0.13), Vector3(-10, 10, 0)], [0.73, "drum", Vector3(0.0, 0.0, 0.085), Vector3(-24, 6, 0)],
		[0.80, "drum", Vector3(0.03, 0.03, 0.09), Vector3(0, 20, 50)], [0.86, "drum", Vector3(0.03, 0.0, 0.06), Vector3(0, 20, 70)],
		[0.97, POCKET, NONE, NONE]],
	"holds": [[0.46, PALM, PISTOL_ROUNDS, Vector3(0.0, 0.012, -0.055)], [0.56, PALM, "", NONE],
		[0.74, PALM, PISTOL_ROUNDS, Vector3(0.0, 0.012, -0.055)], [1.0, PALM, "", NONE]],
	"parts": {"drum": [[0.07, 0.0], [0.13, 1.0], [0.83, 1.0], [0.87, 0.0]]},
	"sounds": [[0.07, "barillet_ouvre"], [0.24, "douilles"], [0.43, "balles_glissent"], [0.70, "balles_glissent"], [0.86, "barillet_ferme"]],
	"events": [[0.18, "drop_casings"]],
}

## Le fusil se couche sur le flanc ; trois cartouches poussées sous le boîtier, puis un coup de pompe.
const SHELL := "munitions/cartouche"
const SHELL_IN := Vector3(0.0, 0.018, -0.055)
const SHELL_NEAR := Vector3(0.05, -0.06, 0.10)
const SHELL_PUSH := Vector3(0.015, -0.025, 0.065)
const SHOTGUN_SIDE := Vector3(-0.10, 0.07, -0.06)
const SHOTGUN_SIDE_DEG := Vector3(14, 12, -48)
const SHOTGUN := {
	"gun": [[0.0, NONE, NONE], [0.12, SHOTGUN_SIDE, SHOTGUN_SIDE_DEG], [0.70, SHOTGUN_SIDE, SHOTGUN_SIDE_DEG], [0.80, Vector3(0.0, 0.01, 0.0), Vector3(4, 0, 0)],
		[0.88, Vector3(0.0, 0.0, 0.02), Vector3(7, 0, -4)], [1.0, NONE, NONE]],
	"left": [[0.0, REST, NONE, NONE], [0.08, POCKET, NONE, NONE],
		[0.16, "port", SHELL_NEAR, Vector3(6, 14, 0)], [0.22, "port", SHELL_PUSH, Vector3(14, 8, 0)], [0.28, POCKET, NONE, NONE],
		[0.36, "port", SHELL_NEAR, Vector3(6, 14, 0)], [0.42, "port", SHELL_PUSH, Vector3(14, 8, 0)], [0.48, POCKET, NONE, NONE],
		[0.56, "port", SHELL_NEAR, Vector3(6, 14, 0)], [0.62, "port", SHELL_PUSH, Vector3(14, 8, 0)], [0.76, REST, NONE, NONE]],
	"holds": [[0.07, PALM, "", NONE], [0.22, PALM, SHELL, SHELL_IN], [0.28, PALM, "", NONE], [0.42, PALM, SHELL, SHELL_IN],
		[0.48, PALM, "", NONE], [0.62, PALM, SHELL, SHELL_IN], [1.0, PALM, "", NONE]],
	"parts": {"pump": [[0.80, 0.0], [0.86, 1.0], [0.93, 0.0]]},
	"sounds": [[0.20, "cartouche_poussee"], [0.40, "cartouche_poussee"], [0.60, "cartouche_poussee"], [0.81, "pompe"]],
	"events": [],
}
## Après chaque tir de fusil : un coup de pompe, la cartouche vide saute.
const SHOTGUN_PUMP := {
	"gun": [[0.0, NONE, NONE], [0.35, Vector3(0.0, 0.01, 0.03), Vector3(8, 0, -6)], [0.7, NONE, Vector3(-2, 0, 0)], [1.0, NONE, NONE]],
	"left": [[0.0, REST, NONE, NONE]],
	"holds": [[1.0, PALM, "", NONE]],
	"parts": {"pump": [[0.15, 0.0], [0.40, 1.0], [0.50, 1.0], [0.75, 0.0]]},
	"sounds": [[0.18, "pompe"]],
	"events": [[0.38, "eject_shell"]],
}
const SHOTGUN_PUMP_AT := 0.35 # secondes après le tir
const SHOTGUN_PUMP_SECONDS := 0.62

## La corde tirée jusqu'à la noix, puis la flèche couchée dans la rainure.
const CROSSBOW_LOW := Vector3(-0.05, -0.02, -0.08)
const CROSSBOW := {
	"gun": [[0.0, NONE, NONE], [0.12, CROSSBOW_LOW, Vector3(2, 2, 10)], [0.44, CROSSBOW_LOW + Vector3(0.0, 0.01, 0.05), Vector3(5, 2, 10)],
		[0.54, CROSSBOW_LOW, Vector3(3, 6, 12)], [0.84, CROSSBOW_LOW, Vector3(3, 6, 12)], [1.0, NONE, NONE]],
	"left": [[0.0, REST, NONE, NONE], [0.13, "string", Vector3(0.0, 0.05, 0.0), NONE], [0.17, "string", NONE, NONE], [0.44, "string", NONE, NONE],
		[0.48, "string", Vector3(0.04, 0.05, 0.01), NONE], [0.58, POCKET, NONE, NONE],
		[0.73, "rail", Vector3(0.03, 0.07, 0.06), Vector3(4, 0, 0)], [0.81, "rail", Vector3(0.0, 0.0, 0.06), Vector3(-4, -14, 0)],
		[0.87, "rail", Vector3(0.06, 0.03, 0.06), Vector3(-4, -14, 0)], [1.0, REST, NONE, NONE]],
	"holds": [[0.06, PALM, "", NONE], [0.58, "across", "", NONE], [0.81, "along", "armes/fleche", Vector3(0.0, 0.0, -0.06)], [0.92, "along", "", NONE],
		[1.0, PALM, "", NONE]],
	"parts": {"drawn": [[0.17, 0.0], [0.44, 1.0]], "arrow": [[0.80, 0.0], [0.81, 1.0]]},
	"sounds": [[0.18, "corde_tendue"], [0.43, "corde_cran"], [0.79, "fleche_posee"]],
	"events": [],
}

## La flèche suivante, encochée sur la corde.
const BOW_RAISED := Vector3(-0.12, 0.06, -0.04)
const BOW := {
	"gun": [[0.0, NONE, NONE], [0.3, BOW_RAISED, Vector3(0, 0, 14)], [0.8, BOW_RAISED, Vector3(0, 0, 14)], [1.0, NONE, NONE]],
	"left": [[0.10, POCKET, NONE, NONE], [0.55, "rail", Vector3(0.08, 0.02, 0.24), NONE], [0.74, "rail", Vector3(0.0, 0.0, 0.20), NONE],
		[0.82, "rail", Vector3(0.05, -0.01, 0.24), NONE], [1.0, POCKET, NONE, NONE]],
	"holds": [[0.74, "along", "armes/fleche", Vector3(0.0, 0.0, -0.20)], [1.0, "along", "", NONE]],
	"parts": {"arrow": [[0.73, 0.0], [0.74, 1.0]]},
	"sounds": [[0.70, "fleche_posee"]],
	"events": [],
}

const OF := {"pistol": PISTOL, "shotgun": SHOTGUN, "crossbow": CROSSBOW, "bow": BOW}
