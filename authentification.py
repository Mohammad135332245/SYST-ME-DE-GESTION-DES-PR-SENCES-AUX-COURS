import data
def connexion():
    print("\n── Connexion ──")
    MAX_TENTATIVES = 3

    for tentative in range(1, MAX_TENTATIVES + 1):
        email    = input("Email    : ").strip()
        password = input("Password : ").strip()

        conn = data.get_connection()
        cur  = conn.cursor(dictionary=True)

        cur.execute(
            "SELECT * FROM utilisateurs WHERE email = %s AND password = %s",
            (email, password)
        )
        user = cur.fetchone()
        if user:
            cur.close(); conn.close()
            print(f"\n Bienvenue {user['nom']} (admin)")
            return "admin", user["id"], user

        cur.execute(
            "SELECT * FROM enseignants WHERE email = %s AND password = %s",
            (email, password)
        )
        user = cur.fetchone()
        if user:
            cur.close(); conn.close()
            user["role"] = "enseignant"
            print(f"\n Bienvenue {user['nom']} (enseignant)")
            return "enseignant", user["id"], user

        cur.execute(
            "SELECT * FROM etudiants WHERE email = %s AND password = %s",
            (email, password)
        )
        user = cur.fetchone()
        if user:
            cur.close(); conn.close()
            user["role"] = "etudiant"
            print(f"\n Bienvenue {user['nom']} (etudiant)")
            return "etudiant", user["id"], user

        cur.close(); conn.close()

        restantes = MAX_TENTATIVES - tentative
        if restantes > 0:
            print(f" Email ou mot de passe incorrect. "
                  f"Tentative(s) restante(s) : {restantes}")
        else:
            print(" Nombre maximum de tentatives atteint. Accès refusé.")

    return None, None, None

def inscription():
    print("\n── Inscription ──")
    print("1. Enseignant")
    print("2. Étudiant")
    choix = input("Votre rôle : ").strip()

    if choix not in ("1", "2"):
        print(" Choix invalide.")
        return None

    nom      = input("Nom complet  : ").strip()
    email    = input("Email        : ").strip()
    password = input("Mot de passe : ").strip()

    conn = data.get_connection()
    cur  = conn.cursor(dictionary=True)

    for table in ("utilisateurs", "enseignants", "etudiants"):
        cur.execute(f"SELECT COUNT(*) as n FROM {table} WHERE email = %s", (email,))
        if cur.fetchone()["n"] > 0:
            cur.close(); conn.close()
            print(" Cet email est déjà utilisé.")
            return None

    if choix == "1":
        matiere = input("Matière      : ").strip()
        cur.execute(
            "INSERT INTO enseignants (nom, email, password, matiere) VALUES (%s, %s, %s, %s)",
            (nom, email, password, matiere)
        )
        conn.commit()
        new_id = cur.lastrowid
        cur.close(); conn.close()
        print(f" Enseignant '{nom}' inscrit avec succès (ID : {new_id}).")
        return {
            "id": new_id, "nom": nom, "email": email,
            "password": password, "matiere": matiere, "role": "enseignant"
        }

    else:
        cne     = input("CNE          : ").strip()
        filiere = input("Filière      : ").strip()

        cur.execute("SELECT COUNT(*) as n FROM etudiants WHERE cne = %s", (cne,))
        if cur.fetchone()["n"] > 0:
            cur.close(); conn.close()
            print(" Ce CNE est déjà utilisé.")
            return None

        cur.execute(
            "INSERT INTO etudiants (nom, email, password, filiere, cne) VALUES (%s, %s, %s, %s, %s)",
            (nom, email, password, filiere, cne)
        )
        conn.commit()
        new_id = cur.lastrowid
        cur.close(); conn.close()
        print(f" Étudiant '{nom}' inscrit avec succès (ID : {new_id}).")
        return {
            "id": new_id, "nom": nom, "email": email,
            "password": password, "filiere": filiere, "cne": cne, "role": "etudiant"
        }


def deconnexion(nom):
    print(f"\n Au revoir, {nom} ! Vous avez bien été déconnecté(e).")
    return True


def modifier_profil(user_id, user_data, table):
    print("\n── Modifier mon profil ──")

    ancien_mdp = input("Mot de passe actuel (pour confirmer) : ").strip()
    if ancien_mdp != user_data["password"]:
        print(" Mot de passe incorrect. Modification annulée.")
        return False

    print("(Laissez vide pour garder la valeur actuelle)")
    nouveau_nom   = input(f"Nouveau nom   [{user_data['nom']}]   : ").strip()
    nouveau_email = input(f"Nouvel email  [{user_data['email']}] : ").strip()
    nouveau_mdp   = input("Nouveau mot de passe                  : ").strip()

    if nouveau_email and nouveau_email != user_data["email"]:
        conn = data.get_connection()
        cur  = conn.cursor(dictionary=True)
        for t in ("utilisateurs", "enseignants", "etudiants"):
            cur.execute(f"SELECT COUNT(*) as n FROM {t} WHERE email = %s", (nouveau_email,))
            if cur.fetchone()["n"] > 0:
                cur.close(); conn.close()
                print(" Cet email est déjà utilisé par un autre compte.")
                return False
        cur.close(); conn.close()

   
    champs  = []
    valeurs = []

    if nouveau_nom:
        champs.append("nom = %s")
        valeurs.append(nouveau_nom)
        user_data["nom"] = nouveau_nom

    if nouveau_email:
        champs.append("email = %s")
        valeurs.append(nouveau_email)
        user_data["email"] = nouveau_email

    if nouveau_mdp:
        champs.append("password = %s")
        valeurs.append(nouveau_mdp)
        user_data["password"] = nouveau_mdp

    if not champs:
        print("  Aucune modification effectuée.")
        return False

    valeurs.append(user_id)
    sql = f"UPDATE {table} SET {', '.join(champs)} WHERE id = %s"

    conn = data.get_connection()
    cur  = conn.cursor()
    cur.execute(sql, tuple(valeurs))
    conn.commit()
    cur.close(); conn.close()

    print(" Profil mis à jour avec succès.")
    return True
