import mysql.connector
import enseignant
import etudiant

def get_connection():
    return mysql.connector.connect(
        host="127.0.0.1", user="root", password="", database="test"
    )

def connexion():
    # Cherche l'utilisateur dans enseignants et etudiants et retourne ses données
    print("\n===== CONNEXION =====")
    tentatives = 0

    while tentatives < 3:
        email    = input("Email    : ").strip()
        password = input("Password : ").strip()

        conn = get_connection()
        cur  = conn.cursor(dictionary=True)

        # Vérifier dans enseignants
        cur.execute("SELECT * FROM enseignants WHERE email=%s AND password=%s", (email, password))
        user = cur.fetchone()
        if user:
            cur.close()
            conn.close()
            print(f"\nBienvenue, {user['nom']} ! (Enseignant)")
            return "enseignant", user['id'], user

        # Vérifier dans etudiants
        cur.execute("SELECT * FROM etudiants WHERE email=%s AND password=%s", (email, password))
        user = cur.fetchone()
        if user:
            cur.close()
            conn.close()
            print(f"\nBienvenue, {user['nom']} ! (Etudiant)")
            return "etudiant", user['id'], user

        cur.close()
        conn.close()

        tentatives += 1
        restantes = 3 - tentatives
        if restantes > 0:
            print(f"Email ou mot de passe incorrect. ({restantes} tentative(s) restante(s))")
        else:
            print("Nombre maximum de tentatives atteint.")

    return None, None, None


def main():
    print("=" * 45)
    print("   TEST — Gestion des présences")
    print("=" * 45)

    while True:
        print("\n1. Se connecter")
        print("0. Quitter")
        choix = input("Votre choix : ").strip()

        if choix == "1":
            role, uid, user_data = connexion()

            if role == "enseignant":
                enseignant.menu_enseignant(uid, user_data)
            elif role == "etudiant":
                etudiant.menu_etudiant(uid, user_data)

        elif choix == "0":
            print("Au revoir !")
            break
        else:
            print("Choix invalide.")

if __name__ == "__main__":
    main()
