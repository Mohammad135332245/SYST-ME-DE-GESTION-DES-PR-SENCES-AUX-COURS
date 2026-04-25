import data
import clear_screan

# ─────────────────────────────────────────────
# MENU
# ─────────────────────────────────────────────

def menu_etudiant(etudiant_id, etudiant_data):
    # Menu principal de l'étudiant connecté
    while True:
        print("\n========================================")
        print("         MENU ÉTUDIANT")
        print("========================================")
        print("  1. Mes informations")
        print("  2. Modifier mes informations")
        print("  3. Mes séances et présences")
        print("  4. Mon bilan de présences")
        print("  5. Déconnexion")
        print("========================================")
        choix = input("  Votre choix : ").strip()

        if choix == "1":
            mes_informations(etudiant_id)
        elif choix == "2":
            modifier_mes_informations(etudiant_id)
        elif choix == "3":
            afficher_mes_seances(etudiant_id)
        elif choix == "4":
            mon_bilan_presences(etudiant_id)
        elif choix == "5":
            print(f"\n  Au revoir !")
            clear_screan.pause()
            clear_screan.refresh()
            break
        else:
            print("  Choix invalide.")

        clear_screan.pause()
        clear_screan.refresh()

# ─────────────────────────────────────────────
# PROFIL
# ─────────────────────────────────────────────

def mes_informations(etudiant_id):
    # find_by_id de data.py — construit un objet Etudiant pour afficher le profil
    row = data.find_by_id("etudiants", etudiant_id)
    if not row:
        print("  Étudiant introuvable.")
        return

    etu = data.Etudiant(
        id       = row["id"],
        nom      = row["nom"],
        email    = row["email"],
        password = row["password"],
        role     = "etudiant",
        filiere  = row["filiere"],
        cne      = row["cne"]
    )

    print("\n  ── Mes Informations ──")
    print(f"  ID      : {etu.id}")
    print(f"  Nom     : {etu.nom}")
    print(f"  Email   : {etu.email}")
    print(f"  Filière : {etu.filiere}")
    print(f"  CNE     : {etu.cne}")

def modifier_mes_informations(etudiant_id):
    # find_by_id de data.py — construit un objet Etudiant puis met à jour la base
    row = data.find_by_id("etudiants", etudiant_id)
    if not row:
        print("  Étudiant introuvable.")
        return

    etu = data.Etudiant(
        id       = row["id"],
        nom      = row["nom"],
        email    = row["email"],
        password = row["password"],
        role     = "etudiant",
        filiere  = row["filiere"],
        cne      = row["cne"]
    )

    print("\n  ── Modifier mes Informations ── (Entrée = garder la valeur actuelle)")
    nom     = input(f"  Nom [{etu.nom}] : ").strip()        or etu.nom
    email   = input(f"  Email [{etu.email}] : ").strip()    or etu.email
    filiere = input(f"  Filière [{etu.filiere}] : ").strip() or etu.filiere
    mdp     = input("  Nouveau mot de passe (laisser vide = inchangé) : ").strip()

    conn = data.get_connection()
    cur  = conn.cursor(dictionary=True)

    # Vérifier si le nouvel email est déjà pris dans etudiants, enseignants ou utilisateurs
    if email != etu.email:
        cur.execute(
            "SELECT id FROM etudiants WHERE email = %s AND id != %s",
            (email, etudiant_id)
        )
        if cur.fetchone():
            print("  Cet email est déjà utilisé par un autre étudiant.")
            cur.close()
            conn.close()
            return
        cur.execute(
            "SELECT id FROM enseignants WHERE email = %s",
            (email,)
        )
        if cur.fetchone():
            print("  Cet email est déjà utilisé par un enseignant.")
            cur.close()
            conn.close()
            return
        cur.execute(
            "SELECT id FROM utilisateurs WHERE email = %s",
            (email,)
        )
        if cur.fetchone():
            print("  Cet email est déjà utilisé.")
            cur.close()
            conn.close()
            return

    if mdp:
        cur.execute(
            "UPDATE etudiants SET nom=%s, email=%s, filiere=%s, password=%s WHERE id=%s",
            (nom, email, filiere, mdp, etudiant_id)
        )
    else:
        cur.execute(
            "UPDATE etudiants SET nom=%s, email=%s, filiere=%s WHERE id=%s",
            (nom, email, filiere, etudiant_id)
        )

    conn.commit()
    cur.close()
    conn.close()
    print("  Informations mises à jour.")

# ─────────────────────────────────────────────
# SÉANCES
# ─────────────────────────────────────────────

def afficher_mes_seances(etudiant_id):
    # Affiche toutes les séances de l'étudiant avec son statut de présence pour chacune
    conn = data.get_connection()
    cur  = conn.cursor(dictionary=True)
    cur.execute("""
        SELECT s.id, m.nom AS module, s.date, s.heure, s.salle,
               COALESCE(p.statut, 'non saisie') AS statut
        FROM seance_etudiants se
        JOIN seances s  ON se.seance_id  = s.id
        JOIN modules m  ON s.module_id   = m.id
        LEFT JOIN presences p ON p.seance_id = s.id AND p.etudiant_id = se.etudiant_id
        WHERE se.etudiant_id = %s
        ORDER BY s.date, s.heure
    """, (etudiant_id,))
    seances = cur.fetchall()
    cur.close()
    conn.close()

    if not seances:
        print("\n  Vous n'êtes inscrit à aucune séance.")
        return

    print(f"\n  {'#':<5} {'Module':<25} {'Date':<14} {'Heure':<8} {'Salle':<12} {'Présence'}")
    print("  " + "-" * 80)
    for s in seances:
        if s["statut"] == "present":
            statut_str = "Présent"
        elif s["statut"] == "absent":
            statut_str = "Absent"
        else:
            statut_str = "Non saisie"
        print(f"  {s['id']:<5} {s['module']:<25} {str(s['date']):<14} {str(s['heure']):<8} {s['salle']:<12} {statut_str}")

# ─────────────────────────────────────────────
# BILAN
# ─────────────────────────────────────────────

def mon_bilan_presences(etudiant_id):
    # Calcule le taux de présence de l'étudiant et alerte si inférieur à 75%
    conn = data.get_connection()
    cur  = conn.cursor(dictionary=True)

    # Nombre total de séances où l'étudiant est inscrit
    cur.execute(
        "SELECT COUNT(*) AS total FROM seance_etudiants WHERE etudiant_id = %s",
        (etudiant_id,)
    )
    total = cur.fetchone()["total"]

    # Présences et absences enregistrées
    cur.execute("""
        SELECT
            SUM(CASE WHEN statut = 'present' THEN 1 ELSE 0 END) AS presents,
            SUM(CASE WHEN statut = 'absent'  THEN 1 ELSE 0 END) AS absents
        FROM presences
        WHERE etudiant_id = %s
    """, (etudiant_id,))
    row = cur.fetchone()
    cur.close()
    conn.close()

    presents    = int(row["presents"] or 0)
    absents     = int(row["absents"]  or 0)
    non_saisies = total - presents - absents
    taux        = round((presents / total) * 100, 1) if total > 0 else 0

    print(f"\n  ════ Bilan de Présences ════")
    print(f"  Total séances      : {total}")
    print(f"  Présences          : {presents}")
    print(f"  Absences           : {absents}")
    print(f"  Non encore saisies : {non_saisies}")
    print(f"  Taux de présence   : {taux}%")

    if total == 0:
        print("  Aucune séance enregistrée.")
    elif taux < 75:
        print("  Attention : votre taux de présence est inférieur à 75% !")
    else:
        print("  Votre taux de présence est satisfaisant.")