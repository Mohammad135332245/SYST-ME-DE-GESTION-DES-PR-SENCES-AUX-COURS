import mysql.connector
import clear_screan
from data import (
    get_connection, get_next_id, find_by_id, remove_by_id, get_nom,
    Module, Seance, Presence
)

def ajouter_module():
    print("\n── Ajouter un module ──")
    nom         = input("Nom        : ").strip()
    code        = input("Code       : ").strip()
    credits_val = input("Crédits    : ").strip()
    description = input("Description: ").strip()
# ida kan credit machi nombre wla ida kan nom w code khawi, rah ghadi y3ti erreur, donc hna kanvalidiw les champs obligatoires
    if not nom or not code or not credits_val.isdigit():
        print("❌ Saisie invalide.")
        return
# ida kan koulchi sah, kanjibo id jdid w kanbniw object module w kaninsertiwh f la base
    mid = get_next_id("modules")
    module = Module(mid, nom, code, int(credits_val), description)

 # ida kan code deja kayn f la base, l'insertion va echouer , donc kancatchiw l'exception pour afficher un message d'erreur
    c = get_connection()
    cur = c.cursor()
    try:
        cur.execute(
            "INSERT INTO modules (nom, code, credits, description) VALUES (%s, %s, %s, %s)",
            (module.nom, module.code, module.credits, module.description)
        )
        c.commit()
        print(f"✅ Module '{nom}' ajouté avec succès.")
    except mysql.connector.IntegrityError:
        print("❌ Code déjà utilisé.")
    finally:
        cur.close(); c.close()
# flwl kan3ytu 3la afficher_modules() bach yban ga3 les modules li kaynin f la base, w kan3ytu 3la find_by_id() bach nvalidiw les IDs li kaynin f la base qbl ma nmodifiwh wla nsupprimih
# ida kan input khawi, kan5alih yb9a kif ma howa, wla ida kan input dyal credits machi nombre, kan5alih yb9a kif ma howa    


def modifier_module():
    print("\n── Modifier un module ──")
    afficher_modules()
    mid = input("ID du module à modifier : ").strip()
    row = find_by_id("modules", mid)
    if not row:
        print("❌ Module introuvable.")
        return

    print(f"(Laisser vide pour conserver la valeur actuelle)")
    nom         = input(f"Nom [{row['nom']}]             : ").strip() or row['nom']
    code        = input(f"Code [{row['code']}]           : ").strip() or row['code']
    credits_raw = input(f"Crédits [{row['credits']}]     : ").strip()
    credits_val = int(credits_raw) if credits_raw.isdigit() else row['credits']
    description = input(f"Description [{row['description']}]: ").strip() or row['description']

    c = get_connection()
    cur = c.cursor()
    try:
        cur.execute(
            "UPDATE modules SET nom=%s, code=%s, credits=%s, description=%s WHERE id=%s",
            (nom, code, credits_val, description, mid)
        )
        c.commit()
        print("✅ Module modifié avec succès.")
    except mysql.connector.IntegrityError:
        print("❌ Code déjà utilisé par un autre module.")
    finally:
        cur.close(); c.close()


#kan afficher les modules flwl
#  kanktbu id li bghina nmss7u
# ida kan chi module kayn f chi seance, kan3tiw message li kay9ol ma n9drush nms7u 7it module kayn f seance, wla ida kan module ma kaynch f la base, kan3tiw message li kay9ol module introuvable
# sinon kanmss7u module

def supprimer_module():
    print("\n── Supprimer un module ──")
    afficher_modules()
    mid = input("ID du module à supprimer : ").strip()

    # Vérifier qu'aucune séance n'utilise ce module
    c = get_connection()
    cur = c.cursor()
    cur.execute("SELECT COUNT(*) FROM seances WHERE module_id = %s", (mid,))
    count = cur.fetchone()[0]
    cur.close(); c.close()

    if count > 0:
        print(f"❌ Impossible : {count} séance(s) utilisent ce module.")
        return

    if remove_by_id("modules", mid):
        print("✅ Module supprimé avec succès.")
    else:
        print("❌ Module introuvable.")




# hada affichage bayna 
# fetchall kayjib ga3 les lignes li kaynin f la table, wla ida kan ma kaynch chi module, kan3tiw message li kay9ol (aucun module)

def afficher_modules():
    print("\n── Liste des modules ──")
    c = get_connection()
    cur = c.cursor(dictionary=True)
    cur.execute("SELECT * FROM modules ORDER BY id")
    rows = cur.fetchall()
    cur.close(); c.close()

    if not rows:
        print("  (aucun module)")
        return
    
    #kan9adu tableau dyal les modules
    # <5  = width 5 characters, <25 = width 25 characters, etc.

    print(f"{'ID':<5} {'Nom':<25} {'Code':<12} {'Crédits':<8} Description")
    print("─" * 70)
    for r in rows:
        print(f"{r['id']:<5} {r['nom']:<25} {r['code']:<12} {r['credits']:<8} {r['description']}")


# hada ta3  les choix dyal l'administrateur f la partie 2, li hiya gestion des modules w séances
def menu_modules():
    actions = {
        "1": ("Ajouter un module",    ajouter_module),
        "2": ("Modifier un module",   modifier_module),
        "3": ("Supprimer un module",  supprimer_module),
        "4": ("Afficher les modules", afficher_modules),
        "0": ("Retour",               None),
    }
    while True:
        print("\n══ Gestion des Modules ══")
        for k, (label, _) in actions.items():
            print(f"  {k}. {label}")
        choix = input("Choix : ").strip()
        if choix == "0":
            break
        elif choix in actions:
            actions[choix][1]()
            clear_screan.pause()
            clear_screan.refresh()
        else:
            print("❌ Option invalide.")



# ══════════════════════════════════════════════════════════
#  SÉANCES
# ══════════════════════════════════════════════════════════
 
def creer_seance():
    print("\n── Créer une séance ──")
 
   
    # kanaffichiw les modules bach user ykhtar li bgha
    afficher_modules()
    module_id_str = input("ID du module : ").strip()
    # kancheckiw wach module kayn f la base
    if not find_by_id("modules", module_id_str):
        print("❌ Module introuvable.")
        return
    module_id = int(module_id_str)
 
  
    # kanakhdo les infos dyal séance b7al date w heure w salle
    date  = input("Date (JJ/MM/AAAA) : ").strip()
    heure = input("Heure (HH:MM)      : ").strip()
    salle = input("Salle              : ").strip()
    # kanvalidiw wach koulchi 3amr
    if not date or not heure or not salle:
        print("❌ Champs obligatoires manquants.")
        return
 
   
    # kanjibo les enseignants men la base
    c = get_connection()
    cur = c.cursor(dictionary=True)
    cur.execute("SELECT id, nom, matiere FROM enseignants ORDER BY id")
    enseignants = cur.fetchall()
    cur.close(); c.close()
 
    # ila ma kayn hata enseignant
    if not enseignants:
        print("❌ Aucun enseignant disponible.")
        return
 
    # kanaffichiw liste dyal enseignants
    print(f"\n{'ID':<5} {'Nom':<25} Matière")
    print("─" * 45)
    for e in enseignants:
        print(f"{e['id']:<5} {e['nom']:<25} {e['matiere']}")
 
    # user kaykhtar enseignant
    enseignant_id_str = input("ID de l'enseignant : ").strip()
    # validation dyal ID
    if not find_by_id("enseignants", enseignant_id_str):
        print("❌ Enseignant introuvable.")
        return
    enseignant_id = int(enseignant_id_str)
 
    
    # kanjibo les étudiants men la base
    c = get_connection()
    cur = c.cursor(dictionary=True)
    cur.execute("SELECT id, nom, filiere, cne FROM etudiants ORDER BY id")
    etudiants = cur.fetchall()
    cur.close(); c.close()
 
    # ila ma kayn hata étudiant
    if not etudiants:
        print("❌ Aucun étudiant disponible.")
        return
 
    # kanaffichiw liste dyal étudiants
    print(f"\n{'ID':<5} {'Nom':<25} {'Filière':<10} CNE")
    print("─" * 50)
    for et in etudiants:
        print(f"{et['id']:<5} {et['nom']:<25} {et['filiere']:<10} {et['cne']}")
 
    # user kaydkhl IDs séparés b virgules
    raw = input("IDs des étudiants (séparés par virgules) : ").strip()
    valid_ids = {et['id'] for et in etudiants}
    etudiants_ids = []
    for tok in raw.split(","):
        tok = tok.strip()
        # kancheckiw wach ID s7i7 w kayn f la base
        if tok.isdigit() and int(tok) in valid_ids:
            etudiants_ids.append(int(tok))
        elif tok:
            print(f"  ⚠️  ID '{tok}' ignoré (invalide).")
    # kan7iydo duplicates
    etudiants_ids = list(set(etudiants_ids))
 

    # kaninseriw séance f la base
    c = get_connection()
    cur = c.cursor()
    try:
        cur.execute(
            "INSERT INTO seances (module_id, date, heure, salle, enseignant_id) VALUES (%s,%s,%s,%s,%s)",
            (module_id, date, heure, salle, enseignant_id)
        )
        # kanjibo ID dyal séance jdida
        seance_id = cur.lastrowid
 
        # kanrbtou étudiants b séance
        if etudiants_ids:
            cur.executemany(
                "INSERT IGNORE INTO seance_etudiants (seance_id, etudiant_id) VALUES (%s,%s)",
                [(seance_id, eid) for eid in etudiants_ids]
            )
 
        c.commit()
        print(f"✅ Séance créée (ID={seance_id}) avec {len(etudiants_ids)} étudiant(s).")
    finally:
        cur.close(); c.close()

def modifier_seance():
    print("\n── Modifier une séance ──")
    # kanaffichiw séances
    afficher_seances()
    sid = input("ID de la séance à modifier : ").strip()
    # kancheckiw wach séance kayna
    row = find_by_id("seances", sid)
    if not row:
        print("❌ Séance introuvable.")
        return
 
 
    # ila ma dkhl walo alors  kankhliw nfs valeur
    print("(Laisser vide pour conserver la valeur actuelle)")
    date  = input(f"Date  [{row['date']}]  : ").strip() or row['date']
    heure = input(f"Heure [{row['heure']}] : ").strip() or row['heure']
    salle = input(f"Salle [{row['salle']}] : ").strip() or row['salle']
 
    # kanModifiw l'enseignant (optionnel) ──
    enseignant_id = row['enseignant_id']
    changer_ens = input("Changer l'enseignant ? (oui/non) : ").strip().lower()
    if changer_ens in ("oui", "o"):
        # kanaffichiw enseignants jdad bach ykhtar
        c = get_connection()
        cur = c.cursor(dictionary=True)
        cur.execute("SELECT id, nom, matiere FROM enseignants ORDER BY id")
        enseignants = cur.fetchall()
        cur.close(); c.close()
 
        print(f"\n{'ID':<5} {'Nom':<25} Matière")
        print("─" * 45)
        for e in enseignants:
            print(f"{e['id']:<5} {e['nom']:<25} {e['matiere']}")
 
        eid_str = input("ID de l'enseignant : ").strip()
        if find_by_id("enseignants", eid_str):
            enseignant_id = int(eid_str)
        else:
            print("❌ Enseignant introuvable, l'ancien est conservé.")
 
    #  Modifier les étudiants (optionnel)
    new_ids = None
    changer_etu = input("Changer la liste des étudiants ? (oui/non) : ").strip().lower()
    if changer_etu in ("oui", "o"):
        # kanaffichiw étudiants bach ykhtar
        c = get_connection()
        cur = c.cursor(dictionary=True)
        cur.execute("SELECT id, nom, filiere, cne FROM etudiants ORDER BY id")
        etudiants = cur.fetchall()
        cur.close(); c.close()
 
        print(f"\n{'ID':<5} {'Nom':<25} {'Filière':<10} CNE")
        print("─" * 50)
        for et in etudiants:
            print(f"{et['id']:<5} {et['nom']:<25} {et['filiere']:<10} {et['cne']}")
 
        raw = input("IDs des étudiants (séparés par virgules) : ").strip()
        valid_ids = {et['id'] for et in etudiants}
        new_ids = []
        for tok in raw.split(","):
            tok = tok.strip()
            if tok.isdigit() and int(tok) in valid_ids:
                new_ids.append(int(tok))
            elif tok:
                print(f"  ⚠️  ID '{tok}' ignoré (invalide).")
        new_ids = list(set(new_ids))
 
  
    # kanupdatiw séance
    c = get_connection()
    cur = c.cursor()
    cur.execute(
        "UPDATE seances SET date=%s, heure=%s, salle=%s, enseignant_id=%s WHERE id=%s",
        (date, heure, salle, enseignant_id, sid)
    )
 
    # ila tbddlou étudiants
    if new_ids is not None:
        # kanms7ou lrelation l9dima
        cur.execute("DELETE FROM seance_etudiants WHERE seance_id=%s", (sid,))
        # kanzidou jdida
        if new_ids:
            cur.executemany(
                "INSERT IGNORE INTO seance_etudiants (seance_id, etudiant_id) VALUES (%s,%s)",
                [(int(sid), eid) for eid in new_ids]
            )
 
    c.commit()
    cur.close(); c.close()
    print("✅ Séance modifiée avec succès.")
 
 
def supprimer_seance():
    print("\n── Supprimer une séance ──")
    afficher_seances()
    sid = input("ID de la séance à supprimer : ").strip()
 
    if not find_by_id("seances", sid):
        print("❌ Séance introuvable.")
        return
 
    c = get_connection()
    cur = c.cursor()
    cur.execute("DELETE FROM presences WHERE seance_id=%s", (sid,))
    cur.execute("DELETE FROM seance_etudiants WHERE seance_id=%s", (sid,))
    cur.execute("DELETE FROM seances WHERE id=%s", (sid,))
    c.commit()
    cur.close(); c.close()
    print("✅ Séance et toutes ses présences supprimées.")
 
 
def afficher_seances():
    print("\n── Liste des séances ──")
    c = get_connection()
    cur = c.cursor(dictionary=True)
    cur.execute("SELECT * FROM seances ORDER BY id")
    rows = cur.fetchall()
    cur.close(); c.close()
 
    if not rows:
        print("  (aucune séance)")
        return
 
    print(f"{'ID':<5} {'Module':<20} {'Date':<12} {'Heure':<7} {'Salle':<12} Enseignant")
    print("─" * 70)
    for r in rows:
        module_nom     = get_nom("modules",     r['module_id'])     or "?"
        enseignant_nom = get_nom("enseignants", r['enseignant_id']) or "?"
        print(f"{r['id']:<5} {module_nom:<20} {r['date']:<12} {r['heure']:<7} {r['salle']:<12} {enseignant_nom}")
 
 
def consulter_presences_admin():
    print("\n── Consulter les présences ──")
    afficher_seances()
    sid = input("ID de la séance : ").strip()
 
    if not find_by_id("seances", sid):
        print("❌ Séance introuvable.")
        return
 
    c = get_connection()
    cur = c.cursor(dictionary=True)
    cur.execute("""
        SELECT e.id, e.nom, e.cne,
               COALESCE(p.statut, 'non enregistré') AS statut
        FROM seance_etudiants se
        JOIN etudiants e ON e.id = se.etudiant_id
        LEFT JOIN presences p ON p.seance_id = se.seance_id AND p.etudiant_id = e.id
        WHERE se.seance_id = %s
        ORDER BY e.nom
    """, (sid,))
    rows = cur.fetchall()
    cur.close(); c.close()
 
    if not rows:
        print("  (aucun étudiant inscrit)")
        return
 
    print(f"\n{'ID':<5} {'Nom':<25} {'CNE':<10} Statut")
    print("─" * 55)
    presents = 0
    absents  = 0
    for r in rows:
        print(f"{r['id']:<5} {r['nom']:<25} {r['cne']:<10} {r['statut']}")
        if r['statut'] == 'présent':
            presents += 1
        elif r['statut'] == 'absent':
            absents += 1
 
    total = len(rows)
    print("─" * 55)
    print(f"  Total inscrits : {total}")
    print(f"  ✅ Présents    : {presents}")
    print(f"  ❌ Absents     : {absents}")
    print(f"  ⚠️  Non enreg. : {total - presents - absents}")
 
 
def menu_seances():
    actions = {
        "1": ("Créer une séance",        creer_seance),
        "2": ("Modifier une séance",     modifier_seance),
        "3": ("Supprimer une séance",    supprimer_seance),
        "4": ("Afficher les séances",    afficher_seances),
      
        "0": ("Retour",                  None),
    }
    while True:
        print("\n══ Gestion des Séances ══")
        for k, (label, _) in actions.items():
            print(f"  {k}. {label}")
        choix = input("Choix : ").strip()
        if choix == "0":
            break
        elif choix in actions:
            actions[choix][1]()
            clear_screan.pause()
            clear_screan.refresh()
        else:
            print("❌ Option invalide.")
 

 #salim azzouzi


