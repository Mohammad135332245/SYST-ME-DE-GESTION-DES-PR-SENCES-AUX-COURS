import mysql.connector

conn = mysql.connector.connect(
    host="127.0.0.1",
    user="root",
    password="",
    database="test"
)
cursor = conn.cursor()

# ── Tables ──────────────────────────────────────────────────

cursor.execute("""
    CREATE TABLE IF NOT EXISTS utilisateurs (
        id INT AUTO_INCREMENT PRIMARY KEY,
        nom VARCHAR(100) NOT NULL,
        email VARCHAR(150) NOT NULL UNIQUE,
        password VARCHAR(100) NOT NULL,
        role VARCHAR(20) NOT NULL
    ) ENGINE=InnoDB
""")

cursor.execute("""
    CREATE TABLE IF NOT EXISTS enseignants (
        id INT AUTO_INCREMENT PRIMARY KEY,
        nom VARCHAR(100) NOT NULL,
        email VARCHAR(150) NOT NULL UNIQUE,
        password VARCHAR(100) NOT NULL,
        matiere VARCHAR(100) NOT NULL
    ) ENGINE=InnoDB
""")

cursor.execute("""
    CREATE TABLE IF NOT EXISTS etudiants (
        id INT AUTO_INCREMENT PRIMARY KEY,
        nom VARCHAR(100) NOT NULL,
        email VARCHAR(150) NOT NULL UNIQUE,
        password VARCHAR(100) NOT NULL,
        filiere VARCHAR(100) NOT NULL,
        cne VARCHAR(50) NOT NULL UNIQUE
    ) ENGINE=InnoDB
""")

cursor.execute("""
    CREATE TABLE IF NOT EXISTS modules (
        id INT AUTO_INCREMENT PRIMARY KEY,
        nom VARCHAR(100) NOT NULL,
        code VARCHAR(50) NOT NULL UNIQUE,
        credits INT NOT NULL,
        description TEXT
    ) ENGINE=InnoDB
""")

cursor.execute("""
    CREATE TABLE IF NOT EXISTS seances (
        id INT AUTO_INCREMENT PRIMARY KEY,
        module_id INT NOT NULL,
        date VARCHAR(20) NOT NULL,
        heure VARCHAR(10) NOT NULL,
        salle VARCHAR(50) NOT NULL,
        enseignant_id INT NOT NULL,
        FOREIGN KEY (module_id) REFERENCES modules(id),
        FOREIGN KEY (enseignant_id) REFERENCES enseignants(id)
    ) ENGINE=InnoDB
""")

cursor.execute("""
    CREATE TABLE IF NOT EXISTS seance_etudiants (
        seance_id INT NOT NULL,
        etudiant_id INT NOT NULL,
        PRIMARY KEY (seance_id, etudiant_id),
        FOREIGN KEY (seance_id) REFERENCES seances(id),
        FOREIGN KEY (etudiant_id) REFERENCES etudiants(id)
    ) ENGINE=InnoDB
""")

cursor.execute("""
    CREATE TABLE IF NOT EXISTS presences (
        id INT AUTO_INCREMENT PRIMARY KEY,
        seance_id INT NOT NULL,
        etudiant_id INT NOT NULL,
        statut VARCHAR(10) NOT NULL,
        FOREIGN KEY (seance_id) REFERENCES seances(id),
        FOREIGN KEY (etudiant_id) REFERENCES etudiants(id)
    ) ENGINE=InnoDB
""")

print("Tables creees avec succes.")

# ── Données initiales (INSERT IGNORE = ignore si déjà inséré) ─

cursor.execute("INSERT IGNORE INTO utilisateurs (nom, email, password, role) VALUES (%s, %s, %s, %s)",
    ("Administrateur", "admin@emsi.ma", "admin123", "admin"))

cursor.executemany("INSERT IGNORE INTO enseignants (nom, email, password, matiere) VALUES (%s, %s, %s, %s)", [
    ("Prof Alami",  "alami@emsi.ma",  "prof123", "Mathematiques"),
    ("Prof Benali", "benali@emsi.ma", "prof456", "Informatique"),
])

cursor.executemany("INSERT IGNORE INTO etudiants (nom, email, password, filiere, cne) VALUES (%s, %s, %s, %s, %s)", [
    ("Ali Karimi",   "ali@emsi.ma",  "etu123", "IIR", "E001"),
    ("Sara Idrissi", "sara@emsi.ma", "etu456", "IIR", "E002"),
    ("Omar Tahiri",  "omar@emsi.ma", "etu789", "GE",  "E003"),
])

cursor.executemany("INSERT IGNORE INTO modules (nom, code, credits, description) VALUES (%s, %s, %s, %s)", [
    ("Algorithmique", "ALGO101", 4, "Bases de l algorithmique"),
    ("Reseaux",       "RES201",  3, "Fondamentaux des reseaux"),
])

cursor.executemany("INSERT IGNORE INTO seances (id, module_id, date, heure, salle, enseignant_id) VALUES (%s, %s, %s, %s, %s, %s)", [
    (1, 1, "20/04/2025", "08:00", "Salle A1", 1),
    (2, 2, "21/04/2025", "10:00", "Salle B2", 2),
])

cursor.executemany("INSERT IGNORE INTO seance_etudiants (seance_id, etudiant_id) VALUES (%s, %s)", [
    (1, 1), (1, 2), (1, 3),
    (2, 1), (2, 2),
])

conn.commit()
print("Donnees inserees avec succes.")