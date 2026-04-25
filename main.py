import authentification
import admin
import admin2
import etudiant
import data
import clear_screan
import enseignant

def afficher_titre():
    print("=" * 52)
    print("   SYSTÈME DE GESTION DES PRÉSENCES AUX COURS")
    print("          EMSI Tanger — 2025 / 2026")
    print("=" * 52)

def router(role, user_id, user_data):
    """
    Redirige vers le bon menu selon le rôle.
    Décommenter les imports + appels quand les modules sont disponibles.
    """
    if role == "admin":
        admin.menu_admin()
    elif role == "enseignant":
        enseignant.menu_enseignant(user_id, user_data)

    elif role == "etudiant":
        etudiant.menu_etudiant(user_id, user_data)

    else:
        print(" Rôle inconnu. Retour au menu principal.")

def _menu_temporaire(user_id, user_data, table, role):
    while True:
        print(f"\n── Menu {role.capitalize()} — {user_data['nom']} ──")
        print("1. Modifier mon profil")
        print("2. Se déconnecter")
        choix = input("Choix : ").strip()

        if choix == "1":
            authentification.modifier_profil(user_id, user_data, table)
        elif choix == "2":
            authentification.deconnexion(user_data["nom"])
            break
        else:
            print(" Option invalide.")

def menu_principal():
    afficher_titre()

    while True:
        print("\n── Menu Principal ──")
        print("1. Se connecter")
        print("2. S'inscrire")
        print("3. Quitter")
        choix = input("Votre choix : ").strip()

        if choix == "1":
            role, user_id, user_data = authentification.connexion()
            if role is not None:
                router(role, user_id, user_data)

        elif choix == "2":
            authentification.inscription()

        elif choix == "3":
            print("\nÀ bientôt !")
            break

        else:
            print(" Option invalide. Veuillez choisir 1, 2 ou 3.")


if __name__ == "__main__":
    menu_principal()
