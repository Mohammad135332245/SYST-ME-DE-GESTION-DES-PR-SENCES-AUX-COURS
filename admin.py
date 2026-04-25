from data import get_connection
import admin2
import clear_screan

def menu_admin():
    while True:
        print("\nMenu Administrateur:")
        print("1. Gérer les étudiants")
        print("2. Gérer les enseignants")
        print("3. Gérer les modules")
        print("4. Gérer les séances")
        print("5. Consulter les présences")
        print("6. Quitter")

        choix = input("Entrez votre choix: ")

        if choix == "1":
            menu_etudiants()
            clear_screan.pause()
            clear_screan.refresh()
        elif choix == "2":
            menu_enseignants()
            clear_screan.pause()
            clear_screan.refresh()
        elif choix == "3":
            admin2.menu_modules()
            clear_screan.pause()
            clear_screan.refresh()
        elif choix == "4":
            admin2.menu_seances()
            clear_screan.pause()
            clear_screan.refresh()
        elif choix == "5":
            admin2.consulter_presences_admin()
            clear_screan.pause()
            clear_screan.refresh()
        elif choix == "6":
            print("Au revoir!")
            break
        else:
            print("Choix invalide, veuillez réessayer.")


def menu_etudiants():
    while True:
        print("\n--- GESTION DES ÉTUDIANTS ---")
        print("1. Ajouter un étudiant")
        print("2. Modifier un étudiant")
        print("3. Supprimer un étudiant")
        print("4. Afficher les étudiants")
        print("5. Rechercher un étudiant")
        print("6. Retour")

        choix = input("Entrez votre choix : ")

        if choix == "1":
            ajouter_etudiant()
            clear_screan.pause()
            clear_screan.refresh()
        elif choix == "2":
            modifier_etudiant()
            clear_screan.pause()
            clear_screan.refresh()
        elif choix == "3":
            supprimer_etudiant()
            clear_screan.pause()
            clear_screan.refresh()
        elif choix == "4":
            afficher_etudiants()
            clear_screan.pause()
            clear_screan.refresh()

        elif choix == "5":
            rechercher_etudiant()
            clear_screan.pause()
            clear_screan.refresh()
        elif choix == "6":
            break
        else:
            print("Choix invalide, veuillez réessayer.")

def afficher_etudiants():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM etudiants")
    etudiants = cursor.fetchall()

    if len(etudiants) == 0:
        print("Aucun étudiant trouvé.")
    else:
        print("\n--- LISTE DES ÉTUDIANTS ---")
        for e in etudiants:
            print(e)

    cursor.close()
    conn.close()    
def ajouter_etudiant():
    conn = get_connection()
    cursor = conn.cursor()

    nom = input("Nom : ")
    email = input("Email : ")
    password = input("Mot de passe : ")
    filiere = input("Filière : ")
    cne = input("CNE : ")

    sql = """
    INSERT INTO etudiants (nom, email, password, filiere, cne)
    VALUES (%s, %s, %s, %s, %s)
    """

    valeurs = (nom, email, password, filiere, cne)

    cursor.execute(sql, valeurs)
    conn.commit()

    print("Étudiant ajouté avec succès !")

    cursor.close()
    conn.close()
def supprimer_etudiant():
    conn = get_connection()
    cursor = conn.cursor()

    id_etudiant = input("Entrez l'ID de l'étudiant à supprimer : ")

    sql = "DELETE FROM etudiants WHERE id = %s"
    cursor.execute(sql, (id_etudiant,))

    conn.commit()

    if cursor.rowcount > 0:
        print("Étudiant supprimé avec succès !")
    else:
        print("Aucun étudiant trouvé avec cet ID.")

    cursor.close()
    conn.close() 
def rechercher_etudiant():
    conn = get_connection()
    cursor = conn.cursor()

    mot_cle = input("Entrez le nom, email, filière ou CNE à rechercher : ")

    sql = """
    SELECT * FROM etudiants
    WHERE nom LIKE %s
       OR email LIKE %s
       OR filiere LIKE %s
       OR cne LIKE %s
    """

    valeur = "%" + mot_cle + "%"
    cursor.execute(sql, (valeur, valeur, valeur, valeur))

    resultats = cursor.fetchall()

    if len(resultats) == 0:
        print("Aucun étudiant trouvé.")
    else:
        print("\n--- RÉSULTATS DE LA RECHERCHE ---")
        for e in resultats:
            print(e)

    cursor.close()
    conn.close() 

def modifier_etudiant():
    conn = get_connection()
    cursor = conn.cursor()

    id_etudiant = input("Entrez l'ID de l'étudiant à modifier : ")

    cursor.execute("SELECT * FROM etudiants WHERE id = %s", (id_etudiant,))
    etudiant = cursor.fetchone()

    if etudiant is None:
        print("Aucun étudiant trouvé avec cet ID.")
        cursor.close()
        conn.close()
        return

    print("Laissez vide si vous ne voulez pas modifier un champ.")

    nom = input("Nouveau nom : ")
    email = input("Nouvel email : ")
    password = input("Nouveau mot de passe : ")
    filiere = input("Nouvelle filière : ")
    cne = input("Nouveau CNE : ")

    if nom == "":
        nom = etudiant[1]
    if email == "":
        email = etudiant[2]
    if password == "":
        password = etudiant[3]
    if filiere == "":
        filiere = etudiant[4]
    if cne == "":
        cne = etudiant[5]

    sql = """
    UPDATE etudiants
    SET nom = %s, email = %s, password = %s, filiere = %s, cne = %s
    WHERE id = %s
    """

    cursor.execute(sql, (nom, email, password, filiere, cne, id_etudiant))
    conn.commit()

    print("Étudiant modifié avec succès !")

    cursor.close()
    conn.close()  

def menu_enseignants():
    while True:
        print("\n--- GESTION DES ENSEIGNANTS ---")
        print("1. Ajouter un enseignant")
        print("2. Afficher les enseignants")
        print("3. Rechercher un enseignant")
        print("4. Retour")

        choix = input("Entrez votre choix : ")

        if choix == "1":
            ajouter_enseignant()
            clear_screan.pause()
            clear_screan.refresh()
        elif choix == "2":
            afficher_enseignants()
            clear_screan.pause()
            clear_screan.refresh()
        elif choix == "3":
            rechercher_enseignant()
            clear_screan.pause()
            clear_screan.refresh()
        elif choix == "4":
            break
        else:
            print("Choix invalide, veuillez réessayer.")
def ajouter_enseignant():
    conn = get_connection()
    cursor = conn.cursor()

    nom = input("Nom : ")
    email = input("Email : ")
    password = input("Mot de passe : ")
    matiere = input("Matière : ")

    sql = """
    INSERT INTO enseignants (nom, email, password, matiere)
    VALUES (%s, %s, %s, %s)
    """

    cursor.execute(sql, (nom, email, password, matiere))
    conn.commit()

    print("Enseignant ajouté avec succès !")

    cursor.close()
    conn.close()
def rechercher_enseignant():
    conn = get_connection()
    cursor = conn.cursor()

    mot_cle = input("Entrez le nom, email ou matière à rechercher : ")

    sql = """
    SELECT * FROM enseignants
    WHERE nom LIKE %s
       OR email LIKE %s
       OR matiere LIKE %s
    """

    valeur = "%" + mot_cle + "%"
    cursor.execute(sql, (valeur, valeur, valeur))

    resultats = cursor.fetchall()

    if len(resultats) == 0:
        print("Aucun enseignant trouvé.")
    else:
        print("\n--- RÉSULTATS DE LA RECHERCHE ---")
        for e in resultats:
            print(e)

    cursor.close()
    conn.close()
def afficher_enseignants():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM enseignants")
    enseignants = cursor.fetchall()

    if len(enseignants) == 0:
        print("Aucun enseignant trouvé.")
    else:
        print("\n--- LISTE DES ENSEIGNANTS ---")
        for e in enseignants:
            print(e)

    cursor.close()
    conn.close()