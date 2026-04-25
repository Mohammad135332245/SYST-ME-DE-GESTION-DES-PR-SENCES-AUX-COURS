import mysql.connector

class Utilisateur:
    def __init__(self, id, nom, email, password, role):
        self.id = id
        self.nom = nom
        self.email = email
        self.password = password
        self.role = role

class Administrateur(Utilisateur):
    def __init__(self, id, nom, email, password, role):
        super().__init__(id, nom, email, password, role)  

class Enseignant(Utilisateur):
    def __init__(self, id, nom, email, password, role, matiere):
        super().__init__(id, nom, email, password, role)  
        self.matiere = matiere

class Etudiant(Utilisateur):
    def __init__(self, id, nom, email, password, role, filiere, cne):
        super().__init__(id, nom, email, password, role)  
        self.filiere = filiere
        self.cne = cne

class Module:
    def __init__(self, id, nom, code, credits, description):
        self.id = id
        self.nom = nom
        self.code = code
        self.credits = credits
        self.description = description

class Seance:
    def __init__(self, id, module_id, date, heure, salle, enseignant_id, etudiants_ids):  
        self.id = id
        self.module_id = module_id
        self.date = date
        self.heure = heure
        self.salle = salle
        self.enseignant_id = enseignant_id
        self.etudiants_ids = etudiants_ids

class Presence:
    def __init__(self, id, seance_id, etudiant_id, statut):
        self.id = id
        self.seance_id = seance_id
        self.etudiant_id = etudiant_id
        self.statut = statut


def get_connection():
    return mysql.connector.connect(
        host="127.0.0.1", user="root", password="", database="test"
    )

def get_next_id(table):
    c = get_connection()
    cur = c.cursor()
    cur.execute(f"SELECT MAX(id) FROM {table}")
    result = cur.fetchone()[0]
    cur.close()
    c.close()
    return (result + 1) if result is not None else 1

def find_by_id(table, uid):
    c = get_connection()
    cur = c.cursor(dictionary=True)
    cur.execute(f"SELECT * FROM {table} WHERE id = %s", (uid,))
    row = cur.fetchone()
    cur.close()
    c.close()
    return row

def remove_by_id(table, uid):
    c = get_connection()
    cur = c.cursor()
    cur.execute(f"DELETE FROM {table} WHERE id = %s", (uid,))
    c.commit()
    affected = cur.rowcount
    cur.close()
    c.close()
    return affected > 0

def get_nom(table, uid):
    c = get_connection()
    cur = c.cursor()
    cur.execute(f"SELECT nom FROM {table} WHERE id = %s", (uid,))
    row = cur.fetchone()
    cur.close()
    c.close()
    return row[0] if row else None