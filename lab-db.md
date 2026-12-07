# Lab: Οι φοιτητές σε βάση δεδομένων MySQL με JDBC

Οδηγός εργαστηρίου, βήμα‑βήμα. Συνεχίζουμε την εφαρμογή **studentlab** του [lab-form.md](lab-form.md). Μέχρι τώρα οι
φοιτητές ζούσαν σε μια `List` στη μνήμη και χάνονταν σε κάθε επανεκκίνηση του Tomcat. Εδώ τους αποθηκεύουμε σε μια
βάση δεδομένων **MySQL**, με τη **JDBC** (Java Database Connectivity).

Στο τέλος του lab:

- οι φοιτητές αποθηκεύονται σε έναν πίνακα `students` της MySQL και **δεν χάνονται** όταν σταματά ο Tomcat,
- τα στοιχεία σύνδεσης (URL, χρήστης, κωδικός) **δεν** είναι γραμμένα στον κώδικα Java, αλλά στο `context.xml`,
- αλλάζει **μόνο** το `StudentRepository`. Οι controllers, οι JSP και η `Student` μένουν όπως ήταν.

> **Από πού ξεκινάμε:** από το project όπως είναι στο **τέλος του βήματος 15** του [lab-form.md](lab-form.md)
> (καταχώρηση, λίστα, προβολή, επεξεργασία και διαγραφή φοιτητή, με τον ΑΜ ως κλειδί). Τα βήματα 16 και 17
> (βαθμοί, μαθήματα) **δεν** χρειάζονται: τα μαθήματα και οι βαθμοί έρχονται στην
> [ενότητα 13](#13-επέκταση-μαθήματα-εγγραφές-και-βαθμοί), κατευθείαν στη βάση.

> **Ξεκινάτε από εδώ;** Κατεβάστε το έτοιμο project, όπως είναι στο τέλος του βήματος 15:
> **[studentlab-step15.zip](studentlab-step15.zip)**.
>
> 1. Αποσυμπιέστε το zip σε έναν φάκελο της επιλογής σας.
> 2. Στο NetBeans: **File → Open Project…** → επιλέξτε τον φάκελο `studentlab` → **Open Project**. Είναι Maven
>    project, οπότε ανοίγει κατευθείαν, χωρίς import.
> 3. Δεξί κλικ στο project → **Run**. Την πρώτη φορά το NetBeans ρωτά σε ποιον server θα γίνει το deploy: διαλέξτε
>    τον Tomcat του [βήματος 1 του lab-form](lab-form.md#1-προετοιμασία-tomcat-στο-netbeans).
> 4. Ελέγξτε ότι δουλεύει: καταχωρήστε έναν φοιτητή με ΑΜ, ανοίξτε τη σελίδα του από τη λίστα, κάντε επεξεργασία
>    και διαγραφή. Οι φοιτητές είναι ακόμα **στη μνήμη**: αυτό αλλάζουμε σε αυτό το lab.
>
> Χρειάζεται JDK 21 ή νεότερο. Το [studentlab.zip](studentlab.zip) του lab-form **δεν** κάνει εδώ: είναι το τέλος του
> βήματος 14, χωρίς ΑΜ και χωρίς προβολή, επεξεργασία και διαγραφή.

## Περιεχόμενα

- [0. Τι θα φτιάξουμε](#0-τι-θα-φτιάξουμε)
- [1. Τι είναι η JDBC](#1-τι-είναι-η-jdbc)
- [2. Εγκατάσταση της MySQL](#2-εγκατάσταση-της-mysql)
- [3. Δημιουργία βάσης και χρήστη](#3-δημιουργία-βάσης-και-χρήστη)
- [4. Ο πίνακας students](#4-ο-πίνακας-students)
- [5. Η βάση μέσα από το NetBeans (προαιρετικό)](#5-η-βάση-μέσα-από-το-netbeans-προαιρετικό)
- [6. Ο JDBC driver στο pom.xml](#6-ο-jdbc-driver-στο-pomxml)
- [7. Τα στοιχεία σύνδεσης στο context.xml](#7-τα-στοιχεία-σύνδεσης-στο-contextxml)
- [8. Η κλάση DatabaseConnection](#8-η-κλάση-databaseconnection)
- [9. Έλεγχος σύνδεσης: ο DbTestController](#9-έλεγχος-σύνδεσης-ο-dbtestcontroller)
- [10. Το StudentRepository με JDBC](#10-το-studentrepository-με-jdbc)
- [11. Εκτέλεση και δοκιμή](#11-εκτέλεση-και-δοκιμή)
- [12. Πώς δουλεύουν όλα μαζί](#12-πώς-δουλεύουν-όλα-μαζί)
- [Εξάσκηση: ένα νέο πεδίο (εξάμηνο)](#εξάσκηση-ένα-νέο-πεδίο-εξάμηνο)
- [13. Επέκταση: μαθήματα, εγγραφές και βαθμοί](#13-επέκταση-μαθήματα-εγγραφές-και-βαθμοί)
- [14. Επέκταση: connection pool με DataSource](#14-επέκταση-connection-pool-με-datasource)
- [Συχνά προβλήματα](#συχνά-προβλήματα)
- [Ασκήσεις](#ασκήσεις)

---

## 0. Τι θα φτιάξουμε

Τα URLs της εφαρμογής είναι **ακριβώς** τα ίδια με του βήματος 15. Προστίθεται μόνο μια σελίδα ελέγχου:

| URL                    | Μέθοδος | Controller          | Τι κάνει                                                |
|------------------------|---------|---------------------|---------------------------------------------------------|
| `/studentlab/testdb`   | GET     | `DbTestController`  | ελέγχει αν η εφαρμογή συνδέεται με τη MySQL (προσωρινό) |

Νέα και αλλαγμένα αρχεία:

```
studentlab/
├── pom.xml                                     + dependency: MySQL JDBC driver
└── src/main/
    ├── java/gr/uniwa/ice/studentlab/
    │   ├── model/
    │   │   └── Student.java                    ίδιο
    │   ├── repository/
    │   │   ├── DatabaseConnection.java         ΝΕΟ   ανοίγει συνδέσεις με τη MySQL
    │   │   └── StudentRepository.java          ΑΛΛΑΖΕΙ: SQL αντί για List στη μνήμη
    │   └── controller/
    │       ├── DbTestController.java           ΝΕΟ   /testdb
    │       └── ... (όλοι οι υπόλοιποι)         ίδιοι
    └── webapp/
        ├── META-INF/
        │   └── context.xml                     + στοιχεία σύνδεσης (DB_URL, DB_USER, DB_PASSWORD)
        └── WEB-INF/views/
            └── ... (όλες οι JSP)               ίδιες
```

Θυμηθείτε τι λέγαμε στην [ενότητα 6 του lab-form](lab-form.md#6-packages-και-οργάνωση-του-κώδικα): *«Όταν η λίστα στη
μνήμη γίνει βάση δεδομένων, θα αλλάξει μόνο το `repository`.»* Αυτό ακριβώς κάνουμε τώρα.

> Στο υλικό για τη JDBC θα συναντήσετε συχνά τον όρο **DAO** (Data Access Object), π.χ. `UserDAO`. Είναι ακριβώς
> ό,τι εμείς λέμε **repository**: η κλάση που κρατά **όλη** την SQL και κρύβει από τους controllers πώς
> αποθηκεύονται τα δεδομένα. Ο controller δεν ξέρει πώς γράφεται ένα `SELECT`· απλώς ζητά «φέρε μου τους φοιτητές».

---

## 1. Τι είναι η JDBC

Η Java μιλάει τη «γλώσσα» των **αντικειμένων** (`Student`, `List<Student>`). Η MySQL μιλάει **SQL**, και
επικοινωνεί μέσα από το δίκτυο με ένα δικό της πρωτόκολλο. Η **JDBC** είναι ο «διερμηνέας» ανάμεσά τους.

![Αρχιτεκτονική JDBC: η εφαρμογή καλεί το JDBC API, ο DriverManager διαλέγει τον MySQL driver, που μιλά με τον MySQL server μέσω TCP](images/lab-db-jdbc.png)

### 1.1 Interfaces και υλοποιήσεις

Το πιο σημαντικό πράγμα: η Java δίνει μόνο **interfaces**, δηλαδή κανόνες, όχι τον κώδικα που κάνει τη δουλειά.

- **Java (`java.sql.*`)**: λέει «χρειάζομαι έναν τρόπο να συνδεθώ (`Connection`), να στείλω μια εντολή
  (`PreparedStatement`) και να πάρω αποτελέσματα (`ResultSet`)».
- **MySQL driver (`com.mysql.cj.jdbc.*`)**: ένα `.jar` που κατεβάζει το Maven. Περιέχει τις κλάσεις που
  **υλοποιούν** αυτά τα interfaces ειδικά για τη MySQL.

Ο κώδικάς μας γράφει μόνο `Connection`, `PreparedStatement`, `ResultSet`. Δεν αναφέρει πουθενά κλάσεις της MySQL
(εκτός από το όνομα του driver, μία φορά). Αν αύριο αλλάξουμε βάση, αλλάζει ο driver και το URL, όχι η λογική.

### 1.2 Οι βασικοί «παίκτες»

| Κλάση / interface   | Ρόλος | Αναλογία |
|---------------------|-------|----------|
| **`Driver`**        | Ξέρει το πρωτόκολλο της MySQL: μετατρέπει τις εντολές μας σε πακέτα (bytes) που ταξιδεύουν στο δίκτυο, στη θύρα 3306. Για τη MySQL είναι η κλάση `com.mysql.cj.jdbc.Driver`. | ο διερμηνέας |
| **`DriverManager`** | Κλάση της Java που κρατά όλους τους drivers που έχουν φορτωθεί. Όταν καλούμε `DriverManager.getConnection(url, ...)`, κοιτάζει το URL: αν ξεκινά με `jdbc:mysql:`, το δίνει στον MySQL driver. | ο τροχονόμος |
| **`Connection`**    | Μια ανοιχτή **συνεδρία** με τη βάση. Από πίσω υπάρχει μια σύνδεση TCP και έχει γίνει έλεγχος username/password. Η δημιουργία της είναι **ακριβή** (χρόνος, πόροι), και πρέπει πάντα να **κλείνει**. | το τηλεφώνημα |
| **`PreparedStatement`** | Μια εντολή SQL με «κενά» (`?`). Στέλνουμε πρώτα την εντολή και μετά, ξεχωριστά, τις τιμές. Είναι ασφαλής απέναντι στο **SQL injection** (ενότητα 10.3). | ο ταχυδρόμος |
| **`ResultSet`**     | Τα αποτελέσματα ενός `SELECT`. Είναι ένας **δείκτης (cursor)** σε γραμμές: με `rs.next()` πάμε στην επόμενη γραμμή, με `rs.getString("name")` διαβάζουμε μια στήλη. | το κουτί με τα αποτελέσματα |

Υπάρχει και το απλό **`Statement`**, που στέλνει την SQL όπως είναι, σε ένα `String`. **Δεν** το χρησιμοποιούμε
για εντολές με τιμές από τον χρήστη (θα δούμε γιατί στην 10.3).

### 1.3 Τι γίνεται σε ένα request, βήμα‑βήμα

1. **Φόρτωση driver:** `Class.forName("com.mysql.cj.jdbc.Driver")` φορτώνει την κλάση του driver, και αυτή
   δηλώνει στον `DriverManager`: «αν σου ζητήσουν URL που ξεκινά με `jdbc:mysql:`, στείλ' τους σε μένα».
2. **Σύνδεση:** `DriverManager.getConnection(url, user, password)`. Ο driver ανοίγει σύνδεση TCP με τη MySQL και
   ελέγχεται ο κωδικός.
3. Επιστρέφεται ένα αντικείμενο της MySQL που **υλοποιεί** το `Connection`.
4. **Αποστολή:** `ps.executeQuery()`. Ο driver στέλνει την εντολή στη MySQL.
5. **Εκτέλεση:** η MySQL εκτελεί την εντολή και βρίσκει τα δεδομένα.
6. **Επιστροφή:** η MySQL στέλνει πίσω τις γραμμές.
7. **Μετατροπή:** ο driver τις δίνει στη Java ως `ResultSet`, και εμείς φτιάχνουμε από αυτές αντικείμενα `Student`.
8. **Κλείσιμο:** κλείνουμε `ResultSet`, `PreparedStatement` και `Connection` (αυτόματα, με try‑with‑resources).

---

## 2. Εγκατάσταση της MySQL

Χρειαζόμαστε έναν **MySQL server** που να τρέχει. Διαλέξτε **έναν** από τους παρακάτω τρόπους.

### 2.1 Windows, χωρίς δικαιώματα διαχειριστή (ZIP)

Ο τρόπος αυτός δουλεύει και στους υπολογιστές του εργαστηρίου, γιατί δεν θέλει εγκατάσταση.

1. Από το <https://dev.mysql.com/downloads/mysql/> επιλέξτε **MySQL Community Server 8.4 LTS**, λειτουργικό
   **Microsoft Windows**, και κατεβάστε το **Windows (x86, 64-bit), ZIP Archive** (όχι το MSI installer).
   Στη σελίδα που ζητά login, πατήστε **«No thanks, just start my download»**.
2. Αποσυμπιέστε το σε έναν φάκελο, π.χ. `C:\mysql` (ή σε ένα USB stick). Μέσα υπάρχει ο φάκελος `bin`.
3. Ανοίξτε ένα **Command Prompt** στον φάκελο `bin` και τρέξτε **μία φορά**:

   ```bat
   mysqld --initialize-insecure --console
   ```

   Φτιάχνει τον φάκελο `data` με τις βάσεις του server. Το `--initialize-insecure` σημαίνει ότι ο διαχειριστής
   `root` **δεν έχει κωδικό** (αποδεκτό μόνο για τοπική χρήση στο εργαστήριο).
4. Ξεκινήστε τον server:

   ```bat
   mysqld --console
   ```

   Όταν δείτε `ready for connections ... port: 3306`, ο server τρέχει. **Αφήστε αυτό το παράθυρο ανοιχτό**: αν το
   κλείσετε, σταματά και ο server. Την επόμενη φορά τρέχετε μόνο αυτή την εντολή (όχι ξανά το `--initialize`).

   Αν η θύρα 3306 είναι πιασμένη (π.χ. τρέχει ήδη άλλη MySQL στον υπολογιστή), σηκώστε τον server σε άλλη θύρα,
   π.χ. 3307:

   ```bat
   mysqld --console --port=3307
   ```

   Τότε η θύρα πρέπει να δίνεται **παντού**: στη σύνδεση `mysql -u root -P 3307 -h 127.0.0.1` (κεφαλαίο `-P`· το
   μικρό `-p` είναι ο κωδικός), στο `mysqladmin -u root -P 3307 -h 127.0.0.1 shutdown` και στο URL του
   `context.xml` ([ενότητα 7](#7-τα-στοιχεία-σύνδεσης-στο-contextxml)): `jdbc:mysql://localhost:3307/studentlab...`.
5. Ανοίξτε ένα **δεύτερο** Command Prompt στον ίδιο φάκελο `bin` και συνδεθείτε ως `root`:

   ```bat
   mysql -u root
   ```

   Βλέπετε την προτροπή `mysql>`. Εδώ θα γράψουμε τις εντολές SQL της [ενότητας 3](#3-δημιουργία-βάσης-και-χρήστη).

> **Από την αρχή, με καθαρά δεδομένα:** όλες οι βάσεις, οι χρήστες και τα δεδομένα του server βρίσκονται στον
> φάκελο `data`. Αν θέλετε να τα σβήσετε όλα (π.χ. μπερδευτήκατε με τους χρήστες ή ξεχάσατε κωδικό), σταματήστε
> πρώτα τον server ([ενότητα 2.4](#24-σταμάτημα-και-επανεκκίνηση-του-server)), σβήστε τον φάκελο `data` και
> ξανατρέξτε το βήμα 3 (`mysqld --initialize-insecure --console`) και μετά το βήμα 4. Από τον φάκελο `bin`:
>
> ```bat
> rmdir /s /q ..\data
> mysqld --initialize-insecure --console
> mysqld --console
> ```
>
> **Προσοχή:** η διαγραφή δεν αναιρείται. Χάνονται η βάση `studentlab`, ο χρήστης της και όλες οι εγγραφές, οπότε
> θα χρειαστεί να ξανατρέξετε τις εντολές των [ενοτήτων 3](#3-δημιουργία-βάσης-και-χρήστη) και
> [4](#4-ο-πίνακας-students). Το ίδιο ισχύει και για το archive του Linux (`rm -rf ../data`).

### 2.2 Linux

Σε Debian/Ubuntu:

```bash
sudo apt install mysql-server
sudo systemctl start mysql
sudo mysql            # σύνδεση ως root (με τον κωδικό του sudo)
```

Χωρίς δικαιώματα διαχειριστή, όπως στα Windows: από την ίδια σελίδα κατεβάστε το **Linux - Generic** archive
(`mysql-8.4.x-linux-glibc2.17-x86_64.tar.xz`), αποσυμπιέστε το και, στον φάκελο `bin`, τρέξτε
`./mysqld --initialize-insecure --console` (μία φορά) και μετά `./mysqld --console`.

> **`Can't connect to local MySQL server through socket '/run/mysqld/mysqld.sock'`:** στο Linux, το `mysql` χωρίς
> `-h` δεν συνδέεται μέσω δικτύου αλλά μέσω ενός αρχείου socket. Ο server του archive φτιάχνει το socket στο
> `/tmp/mysql.sock`, ενώ το `mysql` της διανομής το ψάχνει αλλού. Συνδεθείτε μέσω TCP με
> **`mysql -u root -h 127.0.0.1`** (ή με `--socket=/tmp/mysql.sock`, ή με το `./mysql` του φακέλου `bin` του archive).
> Η εφαρμογή δεν επηρεάζεται: η JDBC συνδέεται πάντα μέσω TCP, στο `localhost:3306`.

### 2.3 Docker

Αν έχετε Docker:

```bash
docker run --name studentlab-mysql -e MYSQL_ROOT_PASSWORD=root -p 3306:3306 -d mysql:8.4
docker exec -it studentlab-mysql mysql -u root -p     # κωδικός: root
```

### 2.4 Σταμάτημα και επανεκκίνηση του server

Ο server σταματά **κανονικά** (αφού γράψει στον δίσκο ό,τι έχει στη μνήμη) με την εντολή SQL `SHUTDOWN`, από μια
σύνδεση ως `root`:

```bash
mysql -u root -h 127.0.0.1 -e "SHUTDOWN;"
```

ή, ισοδύναμα, με το `mysqladmin` (βρίσκεται κι αυτό στον φάκελο `bin`):

```bash
mysqladmin -u root -h 127.0.0.1 shutdown
```

Στα Windows, από τον φάκελο `bin`: `mysqladmin -u root shutdown`.

Το παράθυρο του `mysqld --console` επιστρέφει στην προτροπή. Για να ξεκινήσει ξανά ο server, τρέχετε πάλι
**μόνο** το `mysqld --console` (όχι το `--initialize-insecure`: αυτό γίνεται μία φορά). Οι βάσεις και τα δεδομένα
μένουν στον φάκελο `data`.

| Εγκατάσταση          | Σταμάτημα                                  | Εκκίνηση                          |
|----------------------|--------------------------------------------|-----------------------------------|
| ZIP / archive        | `mysqladmin -u root -h 127.0.0.1 shutdown` | `mysqld --console` στο `bin`      |
| Linux (apt)          | `sudo systemctl stop mysql`                | `sudo systemctl start mysql`      |
| Docker               | `docker stop studentlab-mysql`             | `docker start studentlab-mysql`   |

> **Ctrl+C** στο παράθυρο του server συχνά **δεν** τον σταματά στο Linux, γιατί ο `mysqld` κατά κανόνα αγνοεί αυτό το
> σήμα (SIGINT). Εναλλακτικά, ένα `kill <PID>` (SIGTERM) τον κλείνει κι αυτό κανονικά. **Ποτέ** `kill -9`: κόβει
> τον server απότομα, χωρίς να προλάβει να γράψει στον δίσκο.

> **MySQL στο cloud:** υπάρχουν δωρεάν MySQL βάσεις, π.χ. στο <https://console.clever-cloud.com/> ή στο
> <https://tidbcloud.com/> (το TiDB είναι συμβατό με τη MySQL). Εκεί η βάση και ο χρήστης φτιάχνονται από τη σελίδα
> τους, και σας δίνουν host, θύρα, όνομα βάσης, χρήστη και κωδικό. Τα βάζετε στο `context.xml` της
> [ενότητας 7](#7-τα-στοιχεία-σύνδεσης-στο-contextxml) στη θέση των `localhost`, `studentlab` κ.λπ. Οι βάσεις στο
> cloud συνήθως **απαιτούν SSL**, οπότε στο URL γράφετε `sslMode=REQUIRED` αντί για `useSSL=false`.

---

## 3. Δημιουργία βάσης και χρήστη

Ένας MySQL server έχει πολλές **βάσεις** (databases), και κάθε βάση έχει πίνακες. Φτιάχνουμε μια βάση μόνο για την
εφαρμογή μας, και έναν **χρήστη** με δικαιώματα μόνο σε αυτή. Η εφαρμογή **δεν** συνδέεται ποτέ ως `root`: αν
κάποιος βρει τον κωδικό της, πρέπει να μπορεί να πειράξει μόνο τη δική της βάση.

Στην προτροπή `mysql>` (ως `root`) τρέξτε:

```sql
-- 1. Η βάση. utf8mb4 = πλήρης υποστήριξη Unicode (ελληνικά, emoji)
CREATE DATABASE IF NOT EXISTS studentlab
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

-- 2. Ο χρήστης της εφαρμογής. 'localhost' = συνδέεται μόνο από τον ίδιο υπολογιστή.
CREATE USER 'studentlab'@'localhost' IDENTIFIED BY 'studentlab123';

-- 3. Όλα τα δικαιώματα, αλλά μόνο στη βάση studentlab
GRANT ALL PRIVILEGES ON studentlab.* TO 'studentlab'@'localhost';

-- 4. Ενημέρωση των δικαιωμάτων
FLUSH PRIVILEGES;
```

- **`CHARACTER SET utf8mb4`**: η κωδικοποίηση των κειμένων. Χωρίς αυτήν, τα ελληνικά ονόματα μπορεί να
  αποθηκευτούν ως `???`. (Το παλιό `utf8` της MySQL **δεν** είναι πλήρες UTF‑8· χρησιμοποιούμε πάντα `utf8mb4`.)
- **`'studentlab'@'localhost'`**: στη MySQL ένας χρήστης ορίζεται από το **όνομα** και τον **υπολογιστή** από τον
  οποίο συνδέεται. Με `'%'` αντί για `'localhost'` θα μπορούσε να συνδεθεί από οπουδήποτε.

> **Docker:** ο Tomcat συνδέεται στο container μέσα από τη θύρα 3306, οπότε η MySQL δεν βλέπει τη σύνδεση ως
> `localhost`. Εκεί φτιάξτε τον χρήστη ως `'studentlab'@'%'` (και στο `GRANT`).

Ελέγξτε ότι ο νέος χρήστης συνδέεται. Βγείτε με `exit` και:

```bat
mysql -u studentlab -p studentlab
```

Το πρώτο `studentlab` είναι ο χρήστης, το δεύτερο η βάση. Δίνετε τον κωδικό `studentlab123`.

---

## 4. Ο πίνακας students

Συνδεδεμένοι ως `studentlab` στη βάση `studentlab`, φτιάξτε τον πίνακα:

```sql
CREATE TABLE students (
    am      INT          PRIMARY KEY,
    name    VARCHAR(100) NOT NULL,
    surname VARCHAR(100) NOT NULL,
    email   VARCHAR(255) NOT NULL
);

-- Δύο φοιτητές για αρχή, ώστε η λίστα να μην είναι άδεια
INSERT INTO students (am, name, surname, email) VALUES
    (21390001, 'Γιώργος', 'Παπαδόπουλος', 'gpap@uniwa.gr'),
    (21390002, 'Μαρία',   'Νικολάου',     'mnik@uniwa.gr');

SELECT * FROM students;
```

Ο πίνακας αντιστοιχεί **ένα προς ένα** στην κλάση `Student` του βήματος 15. Κάθε **γραμμή** του πίνακα είναι ένα
αντικείμενο `Student`, και κάθε **στήλη** ένα πεδίο του:

| Στήλη (MySQL)        | Πεδίο (Java)      | Διαβάζουμε με        | Γράφουμε με          |
|----------------------|-------------------|----------------------|----------------------|
| `am INT`             | `int am`          | `rs.getInt("am")`    | `ps.setInt(...)`     |
| `name VARCHAR(100)`  | `String name`     | `rs.getString("name")` | `ps.setString(...)` |
| `surname VARCHAR(100)` | `String surname` | `rs.getString("surname")` | `ps.setString(...)` |
| `email VARCHAR(255)` | `String email`    | `rs.getString("email")` | `ps.setString(...)` |

- **`am INT PRIMARY KEY`**: ο ΑΜ είναι το **primary key**, το κλειδί που συζητήσαμε στην
  [ενότητα 15.1 του lab-form](lab-form.md#151-ο-αμ-ως-μοναδικό-κλειδί). Τώρα η **ίδια η βάση** εγγυάται ότι δεν
  υπάρχουν δύο φοιτητές με τον ίδιο ΑΜ: ένα δεύτερο `INSERT` με ίδιο ΑΜ απορρίπτεται με λάθος
  `Duplicate entry ... for key 'PRIMARY'`.
- **`NOT NULL`**: η στήλη δεν μπορεί να μείνει χωρίς τιμή. Είναι ένας δεύτερος έλεγχος, πίσω από τη `validate()`.
- **`VARCHAR(100)`**: κείμενο **έως** 100 χαρακτήρες.

> **Γιατί όχι `AUTO_INCREMENT`;** Σε πολλά παραδείγματα το κλειδί είναι ένα `id INT PRIMARY KEY AUTO_INCREMENT`: έναν
> αριθμό που δίνει μόνη της η MySQL σε κάθε νέα γραμμή (τεχνητό κλειδί). Εδώ το κλειδί είναι ο ΑΜ, που τον γράφει ο
> χρήστης στη φόρμα (φυσικό κλειδί), οπότε δεν χρειάζεται. Αν θέλαμε και τα δύο, θα γράφαμε
> `id INT PRIMARY KEY AUTO_INCREMENT` και `am INT NOT NULL UNIQUE`.

---

## 5. Η βάση μέσα από το NetBeans (προαιρετικό)

Το NetBeans μπορεί να συνδεθεί κι αυτό με τη MySQL, για να βλέπετε τους πίνακες και να τρέχετε SQL χωρίς το `mysql`
της γραμμής εντολών. Η σύνδεση αυτή είναι **μόνο για εσάς**· η εφαρμογή συνδέεται με τον δικό της τρόπο (ενότητες 6–8).

Χρειάζεται το `.jar` του MySQL driver. Δύο τρόποι να το βρείτε:

- αν έχετε ήδη κάνει το [βήμα 6](#6-ο-jdbc-driver-στο-pomxml) και build, το έχει κατεβάσει το Maven στο
  `~/.m2/repository/com/mysql/mysql-connector-j/8.4.0/mysql-connector-j-8.4.0.jar`
  (στα Windows: `C:\Users\<όνομα>\.m2\...`),
- αλλιώς, από το <https://dev.mysql.com/downloads/connector/j/>: επιλέξτε **Platform Independent**, κατεβάστε το
  ZIP, αποσυμπιέστε το και κρατήστε το **`.jar`** που έχει μέσα (όχι το ZIP).

Στο NetBeans:

1. Καρτέλα **Services** → δεξί κλικ στο **Databases** → **New Connection…**
2. **Driver:** `MySQL (Connector/J driver)`. Αν στο **Driver File(s)** φαίνεται ότι λείπει το αρχείο, πατήστε
   **Add…** και διαλέξτε το `.jar` → **Next**.
3. Συμπληρώστε:

   | Πεδίο       | Τιμή             |
   |-------------|------------------|
   | Host        | `localhost`      |
   | Port        | `3306`           |
   | Database    | `studentlab`     |
   | User Name   | `studentlab`     |
   | Password    | `studentlab123`  |

   Πατήστε **Test Connection**. Πρέπει να δείτε **Connection Succeeded** → **Next** → **Finish**.
   Αν βγει λάθος για «Public Key Retrieval», προσθέστε στο **JDBC URL** στο τέλος `?allowPublicKeyRetrieval=true&useSSL=false`.
4. Η σύνδεση εμφανίζεται κάτω από το **Databases**. Ανοίξτε την → `studentlab` → **Tables** → δεξί κλικ στο
   `students` → **View Data…**: βλέπετε τις γραμμές του πίνακα.
5. Για να τρέξετε δική σας SQL: δεξί κλικ στη σύνδεση → **Execute Command…**, γράψτε την εντολή και πατήστε
   **Run SQL** (**Ctrl+Shift+E**). Με αυτόν τον τρόπο μπορείτε να τρέξετε και το SQL της ενότητας 4.

---

## 6. Ο JDBC driver στο pom.xml

Η εφαρμογή χρειάζεται τον MySQL driver. Ανοίξτε το **Project Files → pom.xml** και, μέσα στο `<dependencies>`,
**κάτω** από τις dependencies της JSTL, προσθέστε:

**Αρχείο:** `pom.xml`

```xml
    <!-- MySQL JDBC driver: υλοποιεί τα interfaces του java.sql για τη MySQL -->
    <dependency>
      <groupId>com.mysql</groupId>
      <artifactId>mysql-connector-j</artifactId>
      <version>8.4.0</version>
    </dependency>
```

Αποθηκεύστε και κάντε δεξί κλικ στο project → **Clean and Build**. Στο **Dependencies** εμφανίζεται πλέον το
`mysql-connector-j-8.4.0.jar`.

- Η dependency **δεν** έχει `<scope>provided</scope>`: ο Tomcat **δεν** έχει τον MySQL driver, οπότε πρέπει να μπει
  μέσα στο `.war` (στο `WEB-INF/lib`), όπως η JSTL.
- Το `java.sql.*` (`Connection`, `PreparedStatement`, ...) **δεν** χρειάζεται dependency: είναι μέρος του JDK.

---

## 7. Τα στοιχεία σύνδεσης στο context.xml

Για να συνδεθεί η εφαρμογή χρειάζεται τρία πράγματα: το **URL** της βάσης, τον **χρήστη** και τον **κωδικό**. Θα
μπορούσαμε να τα γράψουμε μέσα σε μια κλάση Java. Δεν το κάνουμε, για τρεις λόγους:

1. **Ασφάλεια:** ο κωδικός δεν πρέπει να βρίσκεται στον κώδικα, που τον διαβάζουν (και τον ανεβάζουν στο git)
   πολλοί.
2. **Ευκολία αλλαγής:** αν αλλάξει ο κωδικός ή ο server της βάσης, αλλάζουμε ένα αρχείο XML, χωρίς compile.
3. **Διαφορετικά περιβάλλοντα:** στον υπολογιστή σας η βάση είναι στο `localhost`, σε έναν server κάπου αλλού. Ο
   κώδικας μένει ίδιος· αλλάζουν μόνο οι ρυθμίσεις.

Τις ρυθμίσεις τις γράφουμε στο **`context.xml`**, και η Java τις διαβάζει με το **JNDI**.

### 7.1 Το αρχείο

Ανοίξτε το **Web Pages → META-INF → context.xml** (το έφτιαξε το NetBeans· δείτε το
[βήμα 4 του lab-form](lab-form.md#4-καθάρισμα-αρχείων-που-δεν-χρειαζόμαστε)). Αν δεν υπάρχει: δεξί κλικ στο
**Web Pages** → **New → Folder…** → `META-INF`, και μέσα του **New → Other… → XML → XML Document** → `context`.

Βάλτε μέσα στο `<Context>` τα τρία `<Environment>`. Αν το NetBeans είχε ήδη γράψει κάποιο attribute στο `<Context>`
(π.χ. `path="/studentlab"`), κρατήστε το:

**Αρχείο:** `src/main/webapp/META-INF/context.xml`

```xml
<?xml version="1.0" encoding="UTF-8"?>
<Context path="/studentlab">

    <!-- Πού είναι η βάση. Το & γράφεται &amp; μέσα σε XML. -->
    <Environment name="DB_URL"
                 value="jdbc:mysql://localhost:3306/studentlab?useSSL=false&amp;allowPublicKeyRetrieval=true&amp;serverTimezone=UTC"
                 type="java.lang.String" override="false"/>

    <!-- Με ποιον χρήστη συνδέεται η εφαρμογή (ενότητα 3) -->
    <Environment name="DB_USER" value="studentlab"
                 type="java.lang.String" override="false"/>
    <Environment name="DB_PASSWORD" value="studentlab123"
                 type="java.lang.String" override="false"/>

</Context>
```

**Το URL, κομμάτι‑κομμάτι:**

![Το JDBC URL κομμάτι-κομμάτι: jdbc:, mysql:, //localhost, :3306, /studentlab και οι παράμετροι του driver](images/lab-db-url.png)

| Παράμετρος                     | Τι κάνει |
|--------------------------------|----------|
| `useSSL=false`                 | σύνδεση χωρίς κρυπτογράφηση. Αποδεκτό μόνο για `localhost`. |
| `allowPublicKeyRetrieval=true` | η MySQL 8 κρυπτογραφεί τον κωδικό με το δημόσιο κλειδί του server. Χωρίς SSL, ο driver πρέπει να του επιτραπεί να το ζητήσει, αλλιώς παίρνουμε `Public Key Retrieval is not allowed`. |
| `serverTimezone=UTC`           | η ζώνη ώρας του server, για τις ημερομηνίες. Αποφεύγει λάθη σε παλιότερες εγκαταστάσεις. |

> **Προσοχή στο XML:** το `&` έχει ειδική σημασία στο XML, οπότε γράφεται **`&amp;`**. Αν γράψετε σκέτο `&`, ο Tomcat
> δεν μπορεί να διαβάσει το `context.xml` και η εφαρμογή δεν ξεκινά.

> **Κωδικοί και git:** το `context.xml` με πραγματικό κωδικό **δεν** ανεβαίνει σε δημόσιο repository. Στο εργαστήριο
> ο κωδικός `studentlab123` είναι μόνο για τοπική χρήση· σε πραγματική εφαρμογή ο κωδικός ορίζεται στον server (π.χ.
> στο `conf/` του Tomcat ή σε μεταβλητές περιβάλλοντος), όχι μέσα στο project. Στο
> [βήμα 14.4](#144-το-pool-και-ο-κωδικός-στον-tomcat) τον μεταφέρουμε ακριβώς εκεί.

### 7.2 Τι είναι το Context

Σκεφτείτε τον Tomcat σαν μια **πολυκατοικία**:

- Το **Context** είναι το **διαμέρισμα** της δικής σας εφαρμογής μέσα στην πολυκατοικία. Κάθε web εφαρμογή που
  τρέχει στον ίδιο Tomcat (εδώ η `/studentlab`, αλλά και όποια άλλη έχετε κάνει deploy) έχει το δικό της Context.
- Αυτό εξασφαλίζει **απομόνωση**: κάθε εφαρμογή έχει τις δικές της κλάσεις, τις δικές της βιβλιοθήκες (`WEB-INF/lib`)
  και τις δικές της ρυθμίσεις. Αν μια εφαρμογή «κρασάρει» ή αλλάξει μια ρύθμιση, οι άλλες δεν επηρεάζονται.
- Στον κώδικα, το Context της εφαρμογής αντιπροσωπεύεται από το αντικείμενο **`ServletContext`**
  (`getServletContext()` μέσα σε ένα Servlet). Υπάρχει **ένα** για όλη την εφαρμογή, και είναι το «περιβάλλον» μέσα
  στο οποίο ζουν όλα τα Servlets και οι JSP της. Το όνομά του το έχουμε ήδη χρησιμοποιήσει: είναι το
  `request.getContextPath()` (= `/studentlab`) που βάζουμε μπροστά στα redirects και στα links.

**Γιατί φτιάχνουμε το `context.xml`;** Αν το Context είναι το διαμέρισμα, το **`context.xml`** είναι το **συμβόλαιο
μίσθωσης**: γράφει τους ειδικούς όρους και τις «παροχές» που χρειάζεται η εφαρμογή για να λειτουργήσει. Εδώ οι
παροχές είναι τα στοιχεία σύνδεσης με τη βάση, ως **μεταβλητές περιβάλλοντος** (`<Environment>`). Τα κερδίζουμε
όσα είπαμε στην αρχή της ενότητας: ο κωδικός δεν είναι στον κώδικα, αλλάζει χωρίς compile, και η Java τον βρίσκει
μέσω **JNDI** (7.3).

**Γιατί στο `META-INF`;** Ο φάκελος `META-INF` (meta information) είναι ο τυποποιημένος φάκελος της Java για
πληροφορίες σχετικά με το «πακετάρισμα» της εφαρμογής. Βάζοντας το αρχείο στο `src/main/webapp/META-INF/` (στο
`.war` καταλήγει στο `META-INF/context.xml`):

1. **Φορητότητα:** το αρχείο «ταξιδεύει» μαζί με την εφαρμογή. Όταν δώσετε το `.war` σε κάποιον άλλον ή το
   ανεβάσετε σε έναν server, οι ρυθμίσεις πάνε μαζί του.
2. **Αυτόματη αναγνώριση:** ο Tomcat είναι προγραμματισμένος να κοιτάει **ακριβώς** σε αυτό το σημείο όταν ξεκινά
   την εφαρμογή. Αν βρει το αρχείο, φορτώνει αυτόματα τις ρυθμίσεις του.

Συνοπτικά, το `context.xml` στο `META-INF` είναι ο τρόπος να πούμε στον Tomcat: *«Όταν τρέξεις αυτή την εφαρμογή,
φόρτωσε αυτές τις ρυθμίσεις σύνδεσης, ώστε ο κώδικας Java να μπορεί να τις βρει όταν τις χρειαστεί.»*

> **Πού αλλού διαβάζει ο Tomcat ρυθμίσεις Context;** Εκτός από το `META-INF/context.xml` της εφαρμογής, υπάρχουν:
>
> - το **`conf/context.xml`** του Tomcat: ρυθμίσεις για **όλες** τις εφαρμογές του,
> - ένα αρχείο **`conf/Catalina/localhost/studentlab.xml`**: ρυθμίσεις μόνο για την εφαρμογή `studentlab`. Αν υπάρχει,
>   ο Tomcat χρησιμοποιεί **αυτό** και **αγνοεί** το `META-INF/context.xml` της εφαρμογής.
>
> Το δεύτερο το φτιάχνει το **NetBeans**: όταν πατάτε **Run**, αντιγράφει εκεί το περιεχόμενο του
> `META-INF/context.xml` σας και προσθέτει ένα `docBase` που δείχνει στον φάκελο `target/` του project. Γι' αυτό, μετά
> από αλλαγή στο `context.xml`, χρειάζεται νέο **Run** (ή **Clean and Build** και Run): αλλιώς ο Tomcat διαβάζει ακόμα
> το παλιό αντίγραφο. Σε πραγματικό server, οι κωδικοί συχνά μπαίνουν σε αυτά τα αρχεία του `conf/` και όχι στο `.war`,
> ώστε να μη βρίσκονται μέσα στο project.

**`context.xml` ή `web.xml`;** Το project έχει ήδη ένα αρχείο ρυθμίσεων, το `web.xml`
([βήμα 5 του lab-form](lab-form.md#5-το-webxml)). Τα δύο αρχεία δεν κάνουν την ίδια δουλειά:

|                         | **`web.xml`** | **`context.xml`** |
|-------------------------|---------------|-------------------|
| **Θέση**                | `WEB-INF/web.xml` | `META-INF/context.xml` |
| **Ποιος το ορίζει**     | το **πρότυπο** Jakarta Servlet: το καταλαβαίνει κάθε server (Tomcat, Jetty, GlassFish…) | μόνο ο **Tomcat**· άλλοι servers έχουν δικά τους αρχεία |
| **Τι περιγράφει**       | **την ίδια την εφαρμογή**: servlets και mappings, filters, listeners, welcome files, σελίδες λάθους, session timeout, κωδικοποίηση | **το περιβάλλον της εφαρμογής μέσα στον Tomcat**: context path, πόροι (βάση, connection pool), τιμές `<Environment>` |
| **Ποιος το γράφει**     | ο προγραμματιστής | αυτός που κάνει το deploy ή ο διαχειριστής του server |
| **Αλλάζει χωρίς νέο `.war`;** | όχι, είναι μέρος της εφαρμογής | ναι: ένα αρχείο στο `conf/` του Tomcat το αντικαθιστά (δείτε παραπάνω) |

Με την εικόνα της πολυκατοικίας: το **`web.xml`** είναι η **κάτοψη** του διαμερίσματος (ποια δωμάτια έχει και τι
γίνεται στο καθένα, δηλαδή ποιο URL πάει σε ποιο servlet). Το **`context.xml`** είναι το **συμβόλαιο** με τη
συγκεκριμένη πολυκατοικία (ποιες παροχές της δίνει ο Tomcat). Τα στοιχεία της βάσης αλλάζουν από server σε server,
ενώ ο κώδικας μένει ίδιος, γι' αυτό μπαίνουν στο `context.xml`.

### 7.3 Τι είναι το JNDI

Το **JNDI** (Java Naming and Directory Interface) είναι ένας **τηλεφωνικός κατάλογος** για τις Java εφαρμογές: ο
κώδικας ζητά κάτι με ένα **όνομα** και ο server του δίνει την **τιμή**, χωρίς ο κώδικας να ξέρει από πού ήρθε.

1. **Καταχώρηση (Tomcat):** διαβάζοντας το `context.xml`, ο Tomcat γράφει στον κατάλογο της εφαρμογής ότι το όνομα
   `DB_URL` αντιστοιχεί σε `jdbc:mysql://localhost:3306/...`.
2. **Αναζήτηση (Java):** ο κώδικας
   - ανοίγει τον κατάλογο: `new InitialContext()`,
   - πηγαίνει στον «φάκελο» της εφαρμογής: `lookup("java:comp/env")`,
   - ζητά την τιμή: `lookup("DB_URL")`.

Το **`java:comp/env`** διαβάζεται έτσι:

| Κομμάτι | Σημαίνει |
|---------|----------|
| `java:` | το «πρωτόκολλο», όπως το `http:`: ψάχνουμε κάτι στον κατάλογο της Java |
| `comp`  | *component*: η **τρέχουσα** εφαρμογή (η `/studentlab`) |
| `env`   | *environment*: ο υποφάκελος με τις ρυθμίσεις της, εκεί που μπαίνουν τα `<Environment>` |

Δηλαδή το `java:comp/env` είναι ο **ιδιωτικός χώρος** ρυθμίσεων της εφαρμογής, κάτι σαν τον φάκελο «Τα έγγραφά μου».

- **`type="java.lang.String"`**: τι τύπου είναι η τιμή. Ο κώδικας τη διαβάζει ως `String`.
- **`override="false"`**: η τιμή του `context.xml` δεν μπορεί να αντικατασταθεί από το `web.xml` της εφαρμογής.

---

## 8. Η κλάση DatabaseConnection

Μια μικρή κλάση με **μία** δουλειά: να ανοίγει συνδέσεις με τη βάση. Διαβάζει τα στοιχεία από το JNDI και καλεί τον
`DriverManager`. Τη βάζουμε στο package **`repository`**, γιατί τη χρησιμοποιούν μόνο τα repositories.

Δεξί κλικ στο package `gr.uniwa.ice.studentlab.repository` → **New → Java Class…** → `DatabaseConnection`:

**Αρχείο:** `src/main/java/gr/uniwa/ice/studentlab/repository/DatabaseConnection.java`

```java
package gr.uniwa.ice.studentlab.repository;

import java.sql.Connection;
import java.sql.DriverManager;
import java.sql.SQLException;
import javax.naming.Context;
import javax.naming.InitialContext;
import javax.naming.NamingException;

public class DatabaseConnection {

    // Ανοίγει μια νέα σύνδεση με τη βάση. Όποιος την καλεί, πρέπει να την κλείσει.
    public static Connection getConnection() throws SQLException {
        // 1. Φόρτωση του MySQL driver
        try {
            Class.forName("com.mysql.cj.jdbc.Driver");
        } catch (ClassNotFoundException e) {
            throw new SQLException("Δεν βρέθηκε ο MySQL driver. Λείπει από το pom.xml;", e);
        }

        // 2. Τα στοιχεία σύνδεσης, από το context.xml (μέσω JNDI)
        String url = getContextVariable("DB_URL");
        String user = getContextVariable("DB_USER");
        String password = getContextVariable("DB_PASSWORD");

        // 3. Σύνδεση
        return DriverManager.getConnection(url, user, password);
    }

    // Διαβάζει μια τιμή <Environment name="..."> του context.xml
    private static String getContextVariable(String name) throws SQLException {
        try {
            Context initialContext = new InitialContext();                       // ο κατάλογος
            Context env = (Context) initialContext.lookup("java:comp/env");      // ο φάκελος της εφαρμογής
            return (String) env.lookup(name);                                    // η τιμή
        } catch (NamingException e) {
            throw new SQLException("Δεν βρέθηκε η ρύθμιση " + name + " στο context.xml", e);
        }
    }
}
```

**Τι προσέχουμε:**

- **`import javax.naming.Context`**: προσοχή στο `import`. Το NetBeans μπορεί να προτείνει και άλλες κλάσεις με
  όνομα `Context`. Θέλουμε αυτή του **`javax.naming`** (το JNDI είναι μέρος του JDK και κρατά ακόμα το παλιό
  `javax`, σε αντίθεση με τα Servlets που έγιναν `jakarta`).
- **`Class.forName(...)`**: φορτώνει την κλάση του driver, που «γράφεται» στον `DriverManager`. Στις απλές
  εφαρμογές Java δεν χρειάζεται πια (οι νεότεροι drivers γράφονται μόνοι τους), όμως στον **Tomcat**, όταν ο
  driver είναι μέσα στο `.war` της εφαρμογής, ο `DriverManager` δεν τον βρίσκει μόνος του. Γι' αυτό τον φορτώνουμε
  ρητά.

  Πώς «γράφεται»; Όταν μια κλάση φορτώνεται για πρώτη φορά, η JVM τρέχει τα **`static { ... }`** μπλοκ της. Ο
  driver της MySQL έχει ένα τέτοιο μπλοκ, που μοιάζει με αυτό:

  ```java
  public class Driver implements java.sql.Driver {
      static {
          DriverManager.registerDriver(new Driver());   // «γράφομαι» στον DriverManager
      }
      ...
  }
  ```

  Έτσι, όταν αργότερα καλούμε `DriverManager.getConnection("jdbc:mysql://...", ...)`, ο `DriverManager` έχει στη
  λίστα του έναν driver που καταλαβαίνει τα URLs `jdbc:mysql:`. Χωρίς αυτό παίρνουμε `No suitable driver found`.
- Η μέθοδος δηλώνει **`throws SQLException`**, και μόνο αυτό. Τα δύο άλλα λάθη που μπορεί να συμβούν
  (`ClassNotFoundException`, `NamingException`) τα «τυλίγουμε» σε `SQLException` με ένα κατανοητό μήνυμα. Έτσι όποιος
  καλεί τη `getConnection()` χειρίζεται έναν μόνο τύπο λάθους.
- Κάθε κλήση ανοίγει **νέα** σύνδεση. Όποιος την καλεί είναι υπεύθυνος να την **κλείσει** (με try‑with‑resources,
  ενότητα 10.2).

> **Connection pool:** το άνοιγμα μιας σύνδεσης είναι ακριβό (TCP, έλεγχος κωδικού). Εδώ ανοίγουμε μία σε κάθε
> κλήση του repository, που για ένα εργαστήριο είναι μια χαρά. Οι πραγματικές εφαρμογές χρησιμοποιούν ένα
> **connection pool**: ένα «απόθεμα» από ανοιχτές συνδέσεις που ξαναχρησιμοποιούνται. Ο Tomcat έχει έτοιμο pool:
> δηλώνεται στο ίδιο `context.xml` με ένα `<Resource type="javax.sql.DataSource" .../>`, και ο κώδικας κάνει
> `lookup` ένα `DataSource` αντί για τρία `String`. Αυτός είναι ο **ενδεδειγμένος** τρόπος σε Tomcat, και τον φτιάχνουμε
> στην [ενότητα 14](#14-επέκταση-connection-pool-με-datasource), αφού δουλέψει πρώτα η απλή εκδοχή.

---

## 9. Έλεγχος σύνδεσης: ο DbTestController

Πριν αλλάξουμε το repository, ελέγχουμε ότι η εφαρμογή **συνδέεται**. Αν κάτι δεν πάει καλά, είναι πολύ πιο
εύκολο να το βρούμε εδώ, σε μια σελίδα που κάνει μόνο αυτό.

Στο package `gr.uniwa.ice.studentlab.controller`, νέα κλάση `DbTestController`:

**Αρχείο:** `src/main/java/gr/uniwa/ice/studentlab/controller/DbTestController.java`

```java
package gr.uniwa.ice.studentlab.controller;

import gr.uniwa.ice.studentlab.repository.DatabaseConnection;
import jakarta.servlet.ServletException;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.HttpServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import java.io.IOException;
import java.io.PrintWriter;
import java.sql.Connection;
import java.sql.DatabaseMetaData;

// ΠΡΟΣΩΡΙΝΟ: μόνο για να ελέγξουμε τη σύνδεση. Σβήστε το όταν τελειώσετε.
@WebServlet("/testdb")
public class DbTestController extends HttpServlet {

    @Override
    protected void doGet(HttpServletRequest request, HttpServletResponse response)
            throws ServletException, IOException {

        response.setContentType("text/html; charset=UTF-8");
        PrintWriter out = response.getWriter();
        out.println("<h1>Έλεγχος σύνδεσης με τη βάση</h1>");

        try (Connection conn = DatabaseConnection.getConnection()) {
            DatabaseMetaData meta = conn.getMetaData();
            out.println("<p style='color:green'>Επιτυχία!</p>");
            out.println("<p>Βάση: " + meta.getDatabaseProductName() + " " + meta.getDatabaseProductVersion() + "</p>");
            out.println("<p>Driver: " + meta.getDriverName() + " " + meta.getDriverVersion() + "</p>");
        } catch (Exception e) {
            out.println("<p style='color:red'>Αποτυχία: " + e.getMessage() + "</p>");
            out.println("<pre>");
            e.printStackTrace(out);
            out.println("</pre>");
        }
    }
}
```

Πατήστε **Run** και ανοίξτε <http://localhost:8080/studentlab/testdb>. Πρέπει να δείτε:

```
Επιτυχία!
Βάση: MySQL 8.4.x
Driver: MySQL Connector/J mysql-connector-j-8.4.0 ...
```

- **`try (Connection conn = ...)`**: η σύνδεση μπαίνει μέσα στις παρενθέσεις του `try`, οπότε κλείνει **αυτόματα**
  στο τέλος, ακόμα κι αν γίνει λάθος (try‑with‑resources, 10.2).
- **`conn.getMetaData()`**: ρωτάμε τη βάση «ποια είσαι;». Αν απαντήσει `MySQL`, μιλάμε πραγματικά με τον server και
  όχι απλώς με τον driver.
- Εδώ, κατ' εξαίρεση, ο controller γράφει HTML μόνος του (`PrintWriter`), χωρίς JSP. Είναι μια σελίδα για εμάς, όχι
  για τους χρήστες.

Αν δείτε **Αποτυχία**, διαβάστε το μήνυμα και ψάξτε το στα [Συχνά προβλήματα](#συχνά-προβλήματα). **Μην**
προχωρήσετε πριν δείτε «Επιτυχία!».

> Μια σελίδα που δείχνει stack traces και εκδόσεις λογισμικού δίνει πληροφορίες σε όποιον θέλει να επιτεθεί στην
> εφαρμογή. **Σβήστε** τον `DbTestController` όταν βεβαιωθείτε ότι η σύνδεση δουλεύει.

---

## 10. Το StudentRepository με JDBC

Τώρα το κύριο βήμα. Το `StudentRepository` του βήματος 15 έχει πέντε μεθόδους: `save`, `findAll`, `findByAm`,
`update`, `deleteByAm`. Κρατάμε **ακριβώς** τις ίδιες μεθόδους, με τα ίδια ονόματα, παραμέτρους και τύπους
επιστροφής. Αλλάζει μόνο το **σώμα** τους: αντί να ψάχνουν σε μια `List`, στέλνουν SQL στη MySQL.

### 10.1 Ο κώδικας

Αντικαταστήστε **όλο** το `StudentRepository` με:

**Αρχείο:** `src/main/java/gr/uniwa/ice/studentlab/repository/StudentRepository.java`

```java
package gr.uniwa.ice.studentlab.repository;

import gr.uniwa.ice.studentlab.model.Student;
import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.util.ArrayList;
import java.util.List;

public class StudentRepository {

    // INSERT: νέα γραμμή στον πίνακα
    public static void save(Student student) {
        String sql = "INSERT INTO students (am, name, surname, email) VALUES (?, ?, ?, ?)";

        try (Connection conn = DatabaseConnection.getConnection();
             PreparedStatement ps = conn.prepareStatement(sql)) {

            ps.setInt(1, student.getAm());
            ps.setString(2, student.getName());
            ps.setString(3, student.getSurname());
            ps.setString(4, student.getEmail());
            ps.executeUpdate();

        } catch (SQLException e) {
            throw new RuntimeException("Αποτυχία αποθήκευσης φοιτητή", e);
        }
    }

    // SELECT όλων των γραμμών → List<Student>
    public static List<Student> findAll() {
        String sql = "SELECT am, name, surname, email FROM students ORDER BY am";
        List<Student> students = new ArrayList<>();

        try (Connection conn = DatabaseConnection.getConnection();
             PreparedStatement ps = conn.prepareStatement(sql);
             ResultSet rs = ps.executeQuery()) {

            while (rs.next()) {                 // μία επανάληψη για κάθε γραμμή
                students.add(toStudent(rs));
            }

        } catch (SQLException e) {
            throw new RuntimeException("Αποτυχία ανάγνωσης φοιτητών", e);
        }
        return students;
    }

    // SELECT μίας γραμμής με βάση το κλειδί. Επιστρέφει null αν δεν υπάρχει.
    public static Student findByAm(int am) {
        String sql = "SELECT am, name, surname, email FROM students WHERE am = ?";

        try (Connection conn = DatabaseConnection.getConnection();
             PreparedStatement ps = conn.prepareStatement(sql)) {

            ps.setInt(1, am);
            try (ResultSet rs = ps.executeQuery()) {
                if (rs.next()) {
                    return toStudent(rs);
                }
                return null;
            }

        } catch (SQLException e) {
            throw new RuntimeException("Αποτυχία ανάγνωσης φοιτητή " + am, e);
        }
    }

    // UPDATE της γραμμής με τον ίδιο ΑΜ. Επιστρέφει false αν δεν βρέθηκε.
    public static boolean update(Student student) {
        String sql = "UPDATE students SET name = ?, surname = ?, email = ? WHERE am = ?";

        try (Connection conn = DatabaseConnection.getConnection();
             PreparedStatement ps = conn.prepareStatement(sql)) {

            ps.setString(1, student.getName());
            ps.setString(2, student.getSurname());
            ps.setString(3, student.getEmail());
            ps.setInt(4, student.getAm());
            return ps.executeUpdate() > 0;

        } catch (SQLException e) {
            throw new RuntimeException("Αποτυχία αλλαγής φοιτητή " + student.getAm(), e);
        }
    }

    // DELETE της γραμμής με αυτόν τον ΑΜ. Επιστρέφει false αν δεν βρέθηκε.
    public static boolean deleteByAm(int am) {
        String sql = "DELETE FROM students WHERE am = ?";

        try (Connection conn = DatabaseConnection.getConnection();
             PreparedStatement ps = conn.prepareStatement(sql)) {

            ps.setInt(1, am);
            return ps.executeUpdate() > 0;

        } catch (SQLException e) {
            throw new RuntimeException("Αποτυχία διαγραφής φοιτητή " + am, e);
        }
    }

    // Μία γραμμή του ResultSet → ένα αντικείμενο Student
    private static Student toStudent(ResultSet rs) throws SQLException {
        return new Student(
                rs.getString("name"),
                rs.getString("surname"),
                rs.getString("email"),
                rs.getInt("am"));
    }
}
```

Κάθε μέθοδος ακολουθεί το **ίδιο σχήμα**:

1. γράφουμε την εντολή SQL σε ένα `String`, με **`?`** στις θέσεις των τιμών,
2. ανοίγουμε σύνδεση και `PreparedStatement` μέσα σε **try‑with‑resources**,
3. δίνουμε τιμές στα `?` με `setInt` / `setString`,
4. εκτελούμε: **`executeQuery()`** για `SELECT` (επιστρέφει `ResultSet`), **`executeUpdate()`** για
   `INSERT` / `UPDATE` / `DELETE` (επιστρέφει πόσες γραμμές άλλαξαν),
5. αν είναι `SELECT`, μετατρέπουμε τις γραμμές σε αντικείμενα `Student`,
6. αν γίνει `SQLException`, το τυλίγουμε σε `RuntimeException`.

Τα επόμενα υποβήματα εξηγούν το καθένα.

### 10.2 Try‑with‑resources: κάθε σύνδεση κλείνει

```java
try (Connection conn = DatabaseConnection.getConnection();
     PreparedStatement ps = conn.prepareStatement(sql);
     ResultSet rs = ps.executeQuery()) {
    ...
}
```

- Ό,τι δηλώνεται μέσα στις **παρενθέσεις** του `try` κλείνει **αυτόματα** (καλείται η `close()`) στο τέλος του
  block, είτε τελειώσει κανονικά, είτε με `return`, είτε με exception.
- Κλείνουν με την **αντίστροφη** σειρά: πρώτα το `rs`, μετά το `ps`, τέλος το `conn`.
- **Γιατί είναι τόσο σημαντικό:** η MySQL δέχεται περιορισμένο αριθμό συνδέσεων (εξ ορισμού 151). Αν ξεχνάμε να
  κλείνουμε συνδέσεις, μετά από μερικές εκατοντάδες requests η βάση αρνείται νέες (`Too many connections`) και η
  εφαρμογή σταματά να δουλεύει.

Στη `findByAm` το `ResultSet` έχει δικό του, εσωτερικό `try (...)`. Ο λόγος: πρώτα πρέπει να γίνει το
`ps.setInt(1, am)` και **μετά** το `executeQuery()`, οπότε το `ResultSet` δεν μπορεί να μπει στις ίδιες παρενθέσεις
με το `ps`.

### 10.3 PreparedStatement και SQL injection

Γιατί γράφουμε `WHERE am = ?` και `ps.setInt(1, am)`, και όχι απλώς να «κολλήσουμε» την τιμή στο `String`;

Ας πούμε ότι κάνουμε την [άσκηση 3 του lab-form](lab-form.md#ασκήσεις) (αναζήτηση με επώνυμο) με κόλλημα
κειμένου και το απλό `Statement`:

```java
// ΛΑΘΟΣ: ΠΟΤΕ ΕΤΣΙ
String sql = "SELECT * FROM students WHERE surname = '" + surname + "'";
ResultSet rs = conn.createStatement().executeQuery(sql);
```

Αν ο χρήστης γράψει στο πεδίο αναζήτησης `Νικολάου`, η εντολή είναι αυτή που περιμένουμε:

```sql
SELECT * FROM students WHERE surname = 'Νικολάου'
```

Αν όμως γράψει **`' OR '1'='1`**, η εντολή γίνεται:

```sql
SELECT * FROM students WHERE surname = '' OR '1'='1'
```

Η συνθήκη είναι πάντα αληθής και επιστρέφονται **όλοι** οι φοιτητές. Με παρόμοιο τρόπο, σε μια φόρμα login, κάποιος
μπαίνει χωρίς κωδικό, ή σε μια εντολή `DELETE` σβήνει όλο τον πίνακα. Η επίθεση λέγεται **SQL injection**: το κείμενο
του χρήστη γίνεται **μέρος της εντολής SQL**, αντί να είναι απλώς μια τιμή.

Με **`PreparedStatement`**:

```java
String sql = "SELECT am, name, surname, email FROM students WHERE surname = ?";
PreparedStatement ps = conn.prepareStatement(sql);
ps.setString(1, surname);
```

- Η εντολή στέλνεται στη βάση **πρώτα**, με το `?` ως κενή θέση, και η βάση την «προετοιμάζει».
- Η τιμή στέλνεται **μετά, χωριστά**. Ό,τι κι αν περιέχει (εισαγωγικά, `OR`, `;`), η βάση τη χειρίζεται **μόνο ως
  τιμή** και ψάχνει έναν φοιτητή με επώνυμο κυριολεκτικά `' OR '1'='1`. Δεν θα βρει κανέναν.

> **Κανόνας:** κάθε τιμή που προέρχεται από τον χρήστη μπαίνει σε εντολή SQL **μόνο** με `?` και `setXxx(...)`.
> Είναι ο ίδιος κανόνας με το `<c:out>` στις JSP: τα δεδομένα του χρήστη δεν γίνονται ποτέ κώδικας (εκεί HTML, εδώ SQL).

Λεπτομέρειες για τα `?`:

- Μετράνε από το **1** (όχι από το 0), με τη σειρά που εμφανίζονται στην εντολή. Στο `UPDATE` το `am` είναι το
  τέταρτο `?`, γιατί είναι στο `WHERE`, στο τέλος.
- Η μέθοδος ταιριάζει με τον τύπο της στήλης: `setInt` για `INT`, `setString` για `VARCHAR` (δείτε τον πίνακα της
  [ενότητας 4](#4-ο-πίνακας-students)).
- Τα `?` μπαίνουν **μόνο** στη θέση τιμών, όχι ονομάτων πινάκων ή στηλών (`SELECT * FROM ?` δεν δουλεύει).

### 10.4 ResultSet: από γραμμές σε αντικείμενα

```java
while (rs.next()) {
    students.add(toStudent(rs));
}
```

- Ένα `ResultSet` είναι ένας **δείκτης** που στην αρχή βρίσκεται **πριν** από την πρώτη γραμμή. Η **`rs.next()`**
  τον πηγαίνει στην επόμενη γραμμή και επιστρέφει `true`· όταν δεν υπάρχουν άλλες, επιστρέφει `false` και το
  `while` τελειώνει.
- Ο driver δεν φέρνει απαραίτητα όλες τις γραμμές μαζί στη μνήμη. Μπορεί να τις φέρνει σταδιακά από τη βάση,
  ώστε ένα `SELECT` με ένα εκατομμύριο γραμμές να μη γεμίσει τη μνήμη της Java.
- Στη **`findByAm`** περιμένουμε **το πολύ μία** γραμμή (ο ΑΜ είναι primary key), οπότε αρκεί ένα `if (rs.next())`
  αντί για `while`. Αν δεν υπάρχει γραμμή, επιστρέφουμε `null`, όπως έκανε και η παλιά `findByAm`.
- Η **`toStudent`** διαβάζει τις στήλες **της τρέχουσας γραμμής** με το όνομά τους (`rs.getString("name")`,
  `rs.getInt("am")`) και φτιάχνει μια `Student` με τον constructor της. Τη χρησιμοποιούν και η `findAll` και η
  `findByAm`, γι' αυτό είναι ξεχωριστή μέθοδος.

Αυτή η μετατροπή **γραμμή πίνακα → αντικείμενο Java** είναι ο λόγος που υπάρχει η `Student` (ένα «POJO», Plain Old
Java Object). Χωρίς αυτήν, θα μεταφέραμε από το repository στον controller και στη JSP τέσσερις ξεχωριστές τιμές για
κάθε φοιτητή. Με αυτήν, τις «πακετάρουμε» σε ένα αντικείμενο.

> **`ORDER BY am`:** η παλιά λίστα στη μνήμη κρατούσε τους φοιτητές με τη σειρά που καταχωρήθηκαν. Ένας πίνακας
> **δεν** έχει εγγυημένη σειρά: χωρίς `ORDER BY` η MySQL μπορεί να τους επιστρέφει με όποια σειρά τη βολεύει.

### 10.5 executeUpdate: πόσες γραμμές άλλαξαν

```java
return ps.executeUpdate() > 0;
```

Για `INSERT`, `UPDATE` και `DELETE`, η `executeUpdate()` επιστρέφει **πόσες γραμμές** επηρεάστηκαν. Στο `UPDATE` και
στο `DELETE` με `WHERE am = ?` αυτό είναι `1` αν ο φοιτητής υπάρχει και `0` αν όχι. Έτσι οι `update` και `deleteByAm`
κρατούν το ίδιο νόημα με πριν: **`false` αν δεν βρέθηκε ο φοιτητής**, και ο `StudentDeleteController` συνεχίζει να
απαντά με 404.

### 10.6 Τι γίνεται με τα λάθη

Οι μέθοδοι της JDBC πετούν **`SQLException`** όταν κάτι πάει στραβά: η βάση δεν τρέχει, λάθος κωδικός, λάθος στη
SQL, διπλό primary key κ.λπ. Το `SQLException` είναι **checked** exception.

#### Checked και unchecked exceptions

Στη Java τα exceptions χωρίζονται σε δύο είδη, ανάλογα με το πού βρίσκονται στην ιεραρχία των κλάσεων:

```mermaid
flowchart TD
    T["Throwable"] --> E["Error<br/>σοβαρά λάθη της JVM"]
    T --> X["Exception"]
    E --> OOM["OutOfMemoryError"]
    X --> IO["IOException"]
    X --> SQL["SQLException"]
    X --> RT["RuntimeException"]
    RT --> NPE["NullPointerException"]
    RT --> NFE["NumberFormatException"]
    RT --> IAE["IllegalArgumentException"]

    classDef root fill:#eeeeee,stroke:#888888,color:#000000
    classDef checked fill:#fde2e2,stroke:#c0392b,color:#000000
    classDef unchecked fill:#e2f4e2,stroke:#27ae60,color:#000000
    class T root
    class X,IO,SQL checked
    class E,OOM,RT,NPE,NFE,IAE unchecked
```

**Κόκκινο** = checked, **πράσινο** = unchecked. Ο κανόνας είναι απλός: ό,τι βρίσκεται **κάτω από** το
`RuntimeException` ή το `Error` είναι unchecked· όλα τα υπόλοιπα `Exception` είναι checked. Το `SQLException` είναι
παιδί του `Exception` αλλά **όχι** του `RuntimeException`, άρα checked.

- **Checked** είναι κάθε `Exception` που **δεν** είναι `RuntimeException`. Τα ελέγχει ο **compiler**: αν μια μέθοδος
  μπορεί να πετάξει checked exception, ο κώδικας που την καλεί **δεν κάνει compile** αν δεν κάνει ένα από τα δύο:
  - να το **πιάσει** με `try` / `catch`, ή
  - να το **δηλώσει** με `throws` στην υπογραφή του, ώστε να το χειριστεί αυτός που τον καλεί.

  Είναι λάθη που **δεν** οφείλονται σε bug του κώδικά μας αλλά στον «έξω κόσμο»: το δίκτυο, ο δίσκος, η βάση. Η Java
  μας αναγκάζει να σκεφτούμε τι θα γίνει αν συμβούν.
- **Unchecked** είναι τα `RuntimeException` (και τα `Error`). Ο compiler **δεν** μας υποχρεώνει να τα πιάσουμε ή να
  τα δηλώσουμε. Συνήθως δείχνουν **bug** (`null`, λάθος όρισμα) ή κάτι από το οποίο ο κώδικας δεν μπορεί να συνέλθει.
  Το `NumberFormatException` που πιάνει η `parseIntOrNull` είναι unchecked: το πιάνουμε επειδή το **θέλουμε**, όχι
  επειδή μας αναγκάζει ο compiler.

Συνοπτικά:

|                                                     | Checked                                         | Unchecked                                                  |
|-----------------------------------------------------|-------------------------------------------------|------------------------------------------------------------|
| Ο compiler μας αναγκάζει να τα χειριστούμε;         | **Ναι**                                         | Όχι                                                        |
| Συνήθως οφείλονται σε...                            | τον **έξω κόσμο**: βάση, δίκτυο, δίσκος         | **bug στον κώδικά μας**: `null`, λάθος index, λάθος όρισμα |
| Τα αποφεύγουμε γράφοντας σωστό κώδικα;              | **Όχι**: η βάση μπορεί να πέσει όσο σωστός κι αν είναι ο κώδικας | **Ναι**, συνήθως: ελέγχουμε για `null`, διορθώνουμε το bug |
| Παραδείγματα                                        | `SQLException`, `IOException`                   | `NullPointerException`, `IllegalArgumentException`         |

> **Προσοχή στη λέξη «checked»:** δεν σημαίνει «λάθη που ελέγχουμε εμείς» ούτε «λάθη που εξαρτώνται από εμάς». Σημαίνει
> ότι τα ελέγχει ο **compiler**. Η λογική είναι ανάποδη από ό,τι μοιάζει: ένα λάθος που **δεν** μπορούμε να το
> εμποδίσουμε (η βάση έπεσε) μας αναγκάζει τουλάχιστον να σκεφτούμε τι θα κάνουμε όταν συμβεί. Ένα λάθος που είναι
> bug διορθώνεται στον κώδικα, όχι με ένα `catch` παντού, γι' αυτό ο compiler δεν επιμένει.
>
> Η στήλη «συνήθως οφείλονται σε...» είναι **τάση**, όχι κανόνας: το `NumberFormatException` είναι unchecked, αλλά
> προέρχεται από ό,τι πληκτρολόγησε ο χρήστης. Ο μόνος σίγουρος κανόνας είναι η ιεραρχία: ό,τι είναι κάτω από
> `RuntimeException` ή `Error` είναι unchecked.

Τι ελέγχει ο compiler όταν μια μέθοδος καλεί κώδικα που μπορεί να πετάξει exception:

```mermaid
flowchart TD
    A["Η μέθοδος καλεί κώδικα που<br/>μπορεί να πετάξει exception"] --> B{"Είναι RuntimeException<br/>ή Error;"}
    B -- "Ναι: unchecked" --> C["Ο compiler δεν ελέγχει τίποτα.<br/>catch μόνο αν το θέλουμε"]
    B -- "Όχι: checked" --> D{"Το πιάνει με try/catch<br/>ή το δηλώνει με throws;"}
    D -- "Ναι" --> OK["✔ Κάνει compile"]
    D -- "Όχι" --> ERR["✘ compile error:<br/>unreported exception"]

    classDef ok fill:#e2f4e2,stroke:#27ae60,color:#000000
    classDef bad fill:#fde2e2,stroke:#c0392b,color:#000000
    class C,OK ok
    class ERR bad
```

#### Γιατί το τυλίγουμε σε `RuntimeException`

Αν η `save` δήλωνε το λάθος (`public static void save(...) throws SQLException`), το πρόβλημα θα μεταφερόταν στους
controllers, που καλούν τη `save`:

```java
@Override
protected void doPost(HttpServletRequest request, HttpServletResponse response)
        throws ServletException, IOException {        // δεν μπορούμε να προσθέσουμε SQLException εδώ
    ...
    StudentRepository.save(student);                   // compile error: unreported exception SQLException
}
```

- Η `doPost` κάνει **override** τη μέθοδο της `HttpServlet`, που δηλώνει μόνο `throws ServletException, IOException`.
  Μια μέθοδος που κάνει override **δεν** επιτρέπεται να προσθέσει νέα checked exceptions. Άρα κάθε controller θα
  έπρεπε να γράψει δικό του `try` / `catch (SQLException e)`, σε **κάθε** `doGet` και `doPost`.
- Και τι θα έκανε μέσα στο `catch`; Ο controller δεν μπορεί να «διορθώσει» μια βάση που έπεσε. Θα κατέληγε να το
  ξαναπετάξει, δηλαδή να γράψει τον ίδιο κώδικα παντού.
- Οι controllers θα έπρεπε να ξέρουν ότι από πίσω υπάρχει **JDBC**. Αν αύριο το repository διάβαζε από αρχείο ή
  από ένα web service, θα άλλαζαν ξανά. Το `SQLException` είναι λεπτομέρεια του repository και πρέπει να μείνει εκεί.

Γι' αυτό το repository το πιάνει και το τυλίγει σε unchecked exception:

```java
} catch (SQLException e) {
    throw new RuntimeException("Αποτυχία αποθήκευσης φοιτητή", e);
}
```

Το `SQLException` **δεν βγαίνει ποτέ** από το repository. Στο όριο ανάμεσα στο repository και τους controllers
αλλάζει μορφή:

```mermaid
flowchart LR
    subgraph REPO["StudentRepository: ξέρει για JDBC"]
        direction TB
        J["ps.executeUpdate()"] -- "SQLException<br/>(checked)" --> C["catch (SQLException e)"]
        C --> W["throw new RuntimeException(μήνυμα, e)"]
    end
    subgraph CTRL["Controllers: δεν ξέρουν για JDBC"]
        D["doGet() / doPost()<br/>χωρίς try/catch<br/>χωρίς throws SQLException"]
    end
    W -- "RuntimeException<br/>(unchecked)" --> D

    classDef checked fill:#fde2e2,stroke:#c0392b,color:#000000
    classDef unchecked fill:#e2f4e2,stroke:#27ae60,color:#000000
    class J,C checked
    class W,D unchecked
```

Το νέο exception **κουβαλά μέσα του** το αρχικό, ως αιτία (cause). Δεν χάνεται τίποτα, απλώς προστίθεται ένα
«περιτύλιγμα» με το δικό μας μήνυμα:

```mermaid
flowchart LR
    R["<b>RuntimeException</b><br/>Αποτυχία αποθήκευσης φοιτητή"] -- "getCause()" --> S["<b>SQLException</b><br/>Duplicate entry '21390001'<br/>for key 'PRIMARY'"]

    classDef checked fill:#fde2e2,stroke:#c0392b,color:#000000
    classDef unchecked fill:#e2f4e2,stroke:#27ae60,color:#000000
    class R unchecked
    class S checked
```

- Το **`RuntimeException`** είναι **unchecked**: δεν χρειάζεται `throws`, οπότε οι controllers **δεν αλλάζουν
  καθόλου** σε σχέση με το repository που κρατούσε τους φοιτητές στη μνήμη.
- Το αρχικό `e` περνά ως **αιτία** (cause), οπότε στο log φαίνεται και το πραγματικό λάθος της MySQL (`Caused by:
  java.sql.SQLException: ...`). Χωρίς το `e` θα βλέπαμε μόνο «Αποτυχία αποθήκευσης φοιτητή» και όχι το **γιατί**.
- Το μήνυμα λέει **τι** προσπαθούσαμε να κάνουμε (και για ποιον ΑΜ), κάτι που το `SQLException` δεν ξέρει.

Δεν είναι κάτι που επινοήσαμε εδώ: είναι δύο γνωστά patterns μαζί.

- **Exception translation** (ή wrapping): κάθε επίπεδο πετά exceptions που ταιριάζουν στο **δικό του** επίπεδο και
  δεν αφήνει να περάσουν λεπτομέρειες από το επίπεδο κάτω του. Ο Joshua Bloch το διατυπώνει στο *Effective Java* ως
  «Throw exceptions appropriate to the abstraction». Το ίδιο κάνει το Spring, που μετατρέπει κάθε `SQLException` σε
  unchecked `DataAccessException`, και η ίδια η Java με το `UncheckedIOException`, που τυλίγει το `IOException`.
- **Exception chaining**: το αρχικό exception περνά ως **αιτία** (cause) στο νέο, ώστε να μη χάνεται. Γι' αυτό
  υπάρχει ο constructor `RuntimeException(String message, Throwable cause)` και η `getCause()`.

Στην πράξη συνήθως δεν πετάμε σκέτο `RuntimeException` αλλά **δική μας** unchecked κλάση, π.χ.
`class RepositoryException extends RuntimeException`. Έτσι όποιος θέλει μπορεί να πιάσει **μόνο** τα λάθη του
repository με `catch (RepositoryException e)`, χωρίς να πιάνει μαζί κάθε `NullPointerException` ή άλλο bug. Εδώ
κρατάμε το `RuntimeException` για απλότητα.

#### Πώς το χειρίζεται το Servlet και ο Tomcat

Ο controller δεν πιάνει το `RuntimeException`, οπότε αυτό ανεβαίνει προς τα πάνω, από μέθοδο σε μέθοδο:

```mermaid
sequenceDiagram
    participant B as Browser
    participant T as Tomcat
    participant S as HttpServlet.service()
    participant C as StudentFormController.doPost()
    participant R as StudentRepository.save()
    participant DB as MySQL

    B->>T: POST (φόρμα φοιτητή)
    T->>S: service(request, response)
    S->>C: doPost(request, response)
    C->>R: save(student)
    R->>DB: INSERT INTO students ...
    DB--xR: λάθος, π.χ. διπλό ΑΜ
    Note over R: SQLException πιάνεται και<br/>τυλίγεται σε RuntimeException
    R--xC: RuntimeException
    Note over C: δεν το πιάνει: η doPost σταματά,<br/>το sendRedirect δεν εκτελείται
    C--xS: RuntimeException
    Note over S: δεν το πιάνει
    S--xT: RuntimeException
    Note over T: το πιάνει, γράφει το stack trace<br/>στο log (μαζί με το Caused by)
    T-->>B: 500 Internal Server Error
```

Τα βέλη με **×** δείχνουν το exception να ανεβαίνει προς τα πάνω: κάθε μέθοδος που δεν το πιάνει τερματίζει
αμέσως και το δίνει σε αυτήν που την κάλεσε, μέχρι να βρεθεί κάποιος που το πιάνει (εδώ ο Tomcat).

1. Η `doPost` **σταματά** στη γραμμή της `save`. Ό,τι ακολουθεί (π.χ. το `sendRedirect`) **δεν** εκτελείται.
2. Ο **Tomcat** πιάνει κάθε exception που βγαίνει από ένα Servlet. Γράφει στο log (στο **Output** του NetBeans)
   ολόκληρο το stack trace, μαζί με το `Caused by` της MySQL.
3. Στέλνει στον browser απάντηση **500 Internal Server Error**, με τη δική του σελίδα λάθους.
4. Ο server **δεν** πέφτει. Το λάθος αφορά μόνο **αυτό** το request. Τα υπόλοιπα requests, και τα επόμενα,
   εξυπηρετούνται κανονικά. Αν η βάση ξαναγίνει διαθέσιμη, η εφαρμογή δουλεύει ξανά χωρίς επανεκκίνηση.

Η σελίδα 500 του Tomcat δείχνει το stack trace, που είναι χρήσιμο όσο αναπτύσσουμε αλλά όχι για τον τελικό χρήστη. Σε
μια πραγματική εφαρμογή ορίζουμε στο `web.xml` μια δική μας σελίδα λάθους, **σε ένα σημείο** για όλους τους
controllers:

```xml
<error-page>
    <error-code>500</error-code>
    <location>/WEB-INF/views/error.jsp</location>
</error-page>
```

Έτσι ο χρήστης βλέπει ένα φιλικό μήνυμα, ενώ η λεπτομέρεια μένει στο log για τον προγραμματιστή.

> **Γιατί όχι `return false`;** Σε πολλά παραδείγματα θα δείτε `catch (Exception e) { return false; }` ή
> `catch (Exception e) { System.err.println(e); }` και επιστροφή μιας άδειας λίστας. Έτσι το λάθος **κρύβεται**: αν
> η βάση έχει πέσει, η λίστα φοιτητών δείχνει «Δεν υπάρχουν φοιτητές ακόμα», σαν να μην υπάρχει κανένα πρόβλημα, και
> ψάχνουμε για ώρες τι φταίει. Ένα λάθος που δεν ξέρουμε πώς να χειριστούμε το **αφήνουμε να φανεί**.

#### Συνοπτικά: τρεις τρόποι για το `SQLException`

```mermaid
flowchart TD
    Q["Το StudentRepository πιάνει<br/>ένα SQLException. Τι κάνει;"]
    Q --> A["throws SQLException<br/>στην υπογραφή"]
    Q --> B["catch και<br/>return false / άδεια λίστα"]
    Q --> C["catch και<br/>throw new RuntimeException(μήνυμα, e)"]

    A --> A1["✘ Κάθε controller χρειάζεται try/catch.<br/>Οι controllers μαθαίνουν για JDBC"]
    B --> B1["✘ Το λάθος κρύβεται.<br/>Η σελίδα δείχνει «Δεν υπάρχουν φοιτητές»"]
    C --> C1["✔ Οι controllers δεν αλλάζουν.<br/>Ο Tomcat δίνει 500, το log έχει την αιτία"]

    classDef bad fill:#fde2e2,stroke:#c0392b,color:#000000
    classDef good fill:#e2f4e2,stroke:#27ae60,color:#000000
    class A,A1,B,B1 bad
    class C,C1 good
```

### 10.7 Χωρίς `synchronized`

Στο παλιό repository όλες οι μέθοδοι ήταν **`synchronized`**, γιατί πολλά requests μπορεί να πείραζαν ταυτόχρονα την
**ίδια** `ArrayList`, που δεν είναι φτιαγμένη για αυτό. Τώρα:

- κάθε κλήση ανοίγει **δική της** σύνδεση, οπότε τα requests δεν μοιράζονται κανένα αντικείμενο Java,
- την ταυτόχρονη πρόσβαση στα **δεδομένα** τη χειρίζεται η ίδια η **βάση**, που είναι φτιαγμένη ακριβώς για αυτό.

Ένα `synchronized` εδώ θα έκανε τα requests να περιμένουν το ένα το άλλο χωρίς λόγο.

### 10.8 Τι δεν άλλαξε

Ανοίξτε τους controllers και τις JSP: **καμία** αλλαγή. Ο `StudentListController` καλεί ακόμα
`StudentRepository.findAll()` και παίρνει μια `List<Student>`· δεν ξέρει (ούτε τον νοιάζει) ότι πλέον η λίστα
έρχεται από τη MySQL. Το ίδιο και η `Student`: ο constructor της χρησιμοποιείται πλέον και από την `toStudent`.

Αυτό είναι το κέρδος από τον διαχωρισμό σε **model / repository / controller / view**:

| Αν αλλάξει...                              | αλλάζει μόνο...                     |
|--------------------------------------------|-------------------------------------|
| η αποθήκευση (μνήμη → MySQL)               | το `repository`                     |
| ο server της βάσης ή ο κωδικός             | το `context.xml`                    |
| η βάση (MySQL → άλλη)                      | ο driver στο `pom.xml`, το URL και, αν χρειαστεί, η SQL στο `repository` |
| η εμφάνιση μιας σελίδας                    | η JSP                               |

---

## 11. Εκτέλεση και δοκιμή

Βεβαιωθείτε ότι **τρέχει ο MySQL server** (το παράθυρο του `mysqld --console` είναι ανοιχτό). Δεξί κλικ στο project
→ **Clean and Build** και μετά **Run**.

1. Ανοίξτε <http://localhost:8080/studentlab/students>. Βλέπετε τους **δύο φοιτητές** που βάλαμε με `INSERT` στην
   ενότητα 4. Η εφαρμογή διαβάζει πλέον από τη βάση.
2. Καταχωρήστε έναν νέο φοιτητή, με ελληνικά, π.χ. ΑΜ `21390003`. Εμφανίζεται στη λίστα.
3. Ελέγξτε τον **και στη βάση**: στο `mysql>` (ή στο **View Data** του NetBeans) τρέξτε
   `SELECT * FROM students;`. Η νέα γραμμή είναι εκεί, με σωστά ελληνικά.
4. **Η μεγάλη διαφορά:** σταματήστε τον Tomcat (**Services → Servers** → δεξί κλικ στον Tomcat → **Stop**) και
   πατήστε ξανά **Run**. Οι φοιτητές **είναι ακόμα εκεί**. Στο lab-form χάνονταν σε κάθε επανεκκίνηση.
5. Καταχωρήστε φοιτητή με ΑΜ `21390001`: εμφανίζεται «Υπάρχει ήδη φοιτητής με αυτόν τον ΑΜ.» (ο έλεγχος του
   controller, με την `findByAm`, που τώρα κάνει `SELECT`).
6. Ανοίξτε τον φοιτητή `21390002`, πατήστε **Επεξεργασία**, αλλάξτε το email και αποθηκεύστε. Στη βάση:
   `SELECT * FROM students WHERE am = 21390002;` δείχνει το νέο email.
7. Διαγράψτε τον φοιτητή `21390003`. Στη βάση η γραμμή δεν υπάρχει πια, και το
   <http://localhost:8080/studentlab/students/21390003> δίνει **404**.
8. Αλλάξτε έναν φοιτητή **απευθείας στη βάση**:

   ```sql
   UPDATE students SET name = 'Γιάννης' WHERE am = 21390001;
   ```

   Κάντε refresh τη λίστα στον browser: δείχνει το νέο όνομα, χωρίς καμία αλλαγή στην εφαρμογή.
9. Σταματήστε τον MySQL server (κλείστε το παράθυρο του `mysqld --console`) και ανοίξτε τη λίστα: σελίδα **500**.
   Στο **Output** του NetBeans βλέπετε `Αποτυχία ανάγνωσης φοιτητών` και, πιο κάτω (`Caused by`), το πραγματικό
   λάθος: `Communications link failure`. Ξεκινήστε ξανά τον server και κάντε refresh: η εφαρμογή δουλεύει πάλι.
10. Όταν όλα δουλεύουν, **σβήστε** τον `DbTestController` (ενότητα 9).

---

## 12. Πώς δουλεύουν όλα μαζί

Τι γίνεται όταν ο χρήστης ανοίγει τη λίστα φοιτητών:

![Ροή του GET /students: controller, repository, DatabaseConnection (JNDI και DriverManager), SELECT στη MySQL, List<Student>, forward στη JSP](images/lab-db-flow.png)

Και με την αναλογία του **εστιατορίου**, το MVC της εφαρμογής:

| Ρόλος στο εστιατόριο            | Στην εφαρμογή                                   | Τι κάνει |
|---------------------------------|-------------------------------------------------|----------|
| ο πελάτης                       | ο browser                                       | ζητά μια σελίδα |
| ο σερβιτόρος                    | **Controller**: τα Servlets                     | παίρνει την παραγγελία, δεν μαγειρεύει· συντονίζει |
| ο μάγειρας                      | **Model**: `StudentRepository`, `DatabaseConnection` | ξέρει πού είναι τα υλικά και πώς να τα ετοιμάσει (SQL, JDBC) |
| η αποθήκη                       | η βάση MySQL                                    | κρατά τα δεδομένα |
| τα υλικά σε ένα πιάτο           | **Model**: η `Student`                          | τα δεδομένα, «πακεταρισμένα» για να μεταφερθούν |
| το σερβίρισμα                   | **View**: οι JSP                                | πώς φαίνονται τα δεδομένα στον πελάτη |

Ο σερβιτόρος δεν μπαίνει στην αποθήκη, και ο μάγειρας δεν μιλά με τον πελάτη. Γι' αυτό, όταν αλλάξαμε αποθήκη (από
λίστα στη μνήμη σε MySQL), άλλαξε μόνο η δουλειά του μάγειρα.

> **Ο κώδικας μέχρι εδώ:** αν θέλετε το project όπως είναι στο τέλος της ενότητας 12, κατεβάστε το
> **[studentlab-db.zip](studentlab-db.zip)**. Περιέχει το `pom.xml` με τον MySQL driver, το `context.xml` με τα
> στοιχεία σύνδεσης, την `DatabaseConnection` και το `StudentRepository` με JDBC. Τον `DbTestController` **δεν** τον
> περιέχει, αφού τον σβήσαμε στην ενότητα 11.
>
> Το ανοίγετε στο NetBeans όπως το [studentlab-step15.zip](studentlab-step15.zip) στην αρχή του lab. Για να τρέξει
> χρειάζεται τη βάση `studentlab`, τον χρήστη και τον πίνακα `students`
> ([ενότητες 3](#3-δημιουργία-βάσης-και-χρήστη) και [4](#4-ο-πίνακας-students)), και να τρέχει ο MySQL server.

---

## Εξάσκηση: ένα νέο πεδίο (εξάμηνο)

Στην [10.8](#108-τι-δεν-άλλαξε) είδαμε ότι όταν αλλάζει ο **τρόπος αποθήκευσης**, αλλάζει μόνο το repository. Τι
γίνεται όμως όταν αλλάζουν τα **ίδια τα δεδομένα**; Προσθέστε στον φοιτητή το **εξάμηνο** (`semester`): ένας ακέραιος
από 1 έως 12, που τον γράφει ο χρήστης στη φόρμα καταχώρησης και στη φόρμα επεξεργασίας, και φαίνεται στη λίστα και
στη σελίδα του φοιτητή.

Κάθε αλλαγή είναι μία ή δύο γραμμές, αλλά αγγίζει **όλα τα επίπεδα**: βάση, model, repository, controllers, JSP.
Κάντε τα βήματα με τη σειρά και ανοίξτε τη λύση κάθε βήματος μόνο αφού δοκιμάσετε.

**Τι πρέπει να αλλάξει (1 εντολή SQL και 8 αρχεία):**

- [ ] **Βάση**: νέα στήλη `semester` στον πίνακα `students`
- [ ] **`Student.java`**: πεδίο, constructor, getter, κανόνας στη `validate()`
- [ ] **`StudentRepository.java`**: `INSERT`, οι δύο `SELECT`, `UPDATE`, `toStudent`
- [ ] **`StudentFormController.java`** και **`StudentEditController.java`**: διαβάζουν το εξάμηνο από τη φόρμα
- [ ] **`student-form.jsp`** και **`student-edit.jsp`**: νέο πεδίο στη φόρμα
- [ ] **`student-list.jsp`** και **`student-view.jsp`**: εμφάνιση του εξαμήνου

### Βήμα 1: η στήλη στη βάση

Στο `mysql>` (ή στο NetBeans), προσθέστε στον πίνακα `students` μια στήλη `semester` τύπου `INT`, **υποχρεωτική**
(`NOT NULL`). Προσοχή: ο πίνακας έχει ήδη φοιτητές. Τι τιμή θα πάρουν αυτοί στη νέα στήλη;

Υπόδειξη: `ALTER TABLE ... ADD ...` και `DEFAULT`. Ελέγξτε με `SELECT * FROM students;`.

<details>
<summary><strong>Λύση βήματος 1</strong></summary>

```sql
ALTER TABLE students ADD semester INT NOT NULL DEFAULT 1;

SELECT * FROM students;
```

Οι φοιτητές που υπάρχουν ήδη παίρνουν την τιμή του **`DEFAULT`** (`1`). Χωρίς `DEFAULT`, η MySQL θα τους έβαζε την
«κενή» τιμή του `INT`, δηλαδή `0`, που δεν είναι έγκυρο εξάμηνο: η `validate()` του βήματος 2 θα απέρριπτε κάθε
αποθήκευση στη φόρμα επεξεργασίας τους.

</details>

### Βήμα 2: η Student

Στη `Student`:

- νέο πεδίο `int semester`,
- νέα, **πέμπτη** παράμετρος στον constructor (μετά το `am`),
- getter `getSemester()`,
- κανόνας στη `validate()`: αν το εξάμηνο δεν είναι από 1 έως 12, λάθος στο κλειδί `"semester"`.

Μόλις αλλάξετε τον constructor, το project **δεν κάνει compile**. Αυτό είναι χρήσιμο: τα κόκκινα σημάδια του
NetBeans δείχνουν **κάθε** σημείο που φτιάχνει `Student`, δηλαδή τι μένει να αλλάξετε στα επόμενα βήματα. Πόσα
είναι;

<details>
<summary><strong>Λύση βήματος 2</strong></summary>

**Αρχείο:** `src/main/java/gr/uniwa/ice/studentlab/model/Student.java`, τα σημεία που αλλάζουν:

```java
    private int am;
    private int semester;    // εξάμηνο: 1 έως 12

    public Student(String name, String surname, String email, int am, int semester) {
        this.name = name;
        this.surname = surname;
        this.email = email;
        this.am = am;
        this.semester = semester;
    }

    public int getSemester() {
        return semester;
    }
```

Και στη `validate()`, πριν από το `return errors;`:

```java
        if (semester < 1 || semester > 12) {
            errors.put("semester", "Το εξάμηνο πρέπει να είναι από 1 έως 12.");
        }
```

Τα σημεία που δεν κάνουν πλέον compile είναι **τρία**: η `toStudent` του `StudentRepository` και οι `doPost` των
`StudentFormController` και `StudentEditController`.

</details>

### Βήμα 3: το StudentRepository

Το εξάμηνο πρέπει να **γράφεται** στη βάση και να **διαβάζεται** από αυτήν. Ελέγξτε μία προς μία τις μεθόδους:

- **`save`**: τη στήλη στο `INSERT`, ένα ακόμη `?`, ένα ακόμη `setInt`.
- **`findAll`** και **`findByAm`**: τη στήλη στο `SELECT`. Και στις **δύο**.
- **`update`**: τη στήλη στο `SET`. Προσοχή στη **σειρά των `?`**: ποιον αριθμό έχει τώρα το `?` του `WHERE am = ?`;
- **`toStudent`**: διαβάζει τη στήλη και την περνά στον constructor.
- Η `deleteByAm` δεν αλλάζει. Γιατί;

<details>
<summary><strong>Λύση βήματος 3</strong></summary>

**Αρχείο:** `src/main/java/gr/uniwa/ice/studentlab/repository/StudentRepository.java`, τα σημεία που αλλάζουν:

```java
    // save
        String sql = "INSERT INTO students (am, name, surname, email, semester) VALUES (?, ?, ?, ?, ?)";
        ...
            ps.setString(4, student.getEmail());
            ps.setInt(5, student.getSemester());
            ps.executeUpdate();

    // findAll
        String sql = "SELECT am, name, surname, email, semester FROM students ORDER BY am";

    // findByAm
        String sql = "SELECT am, name, surname, email, semester FROM students WHERE am = ?";

    // update
        String sql = "UPDATE students SET name = ?, surname = ?, email = ?, semester = ? WHERE am = ?";
        ...
            ps.setString(3, student.getEmail());
            ps.setInt(4, student.getSemester());
            ps.setInt(5, student.getAm());          // ήταν 4: το am μετακινήθηκε μία θέση
            return ps.executeUpdate() > 0;

    // toStudent
        return new Student(
                rs.getString("name"),
                rs.getString("surname"),
                rs.getString("email"),
                rs.getInt("am"),
                rs.getInt("semester"));
```

- Τα `?` μετράνε με τη σειρά που εμφανίζονται στην εντολή. Στο `UPDATE` το νέο `semester = ?` μπήκε **πριν** από
  το `WHERE`, οπότε το `am` έγινε το **πέμπτο** `?`.
- Η `deleteByAm` δεν αλλάζει, γιατί σβήνει όλη τη γραμμή με βάση μόνο τον ΑΜ. Δεν την ενδιαφέρουν οι υπόλοιπες στήλες.

</details>

### Βήμα 4: οι controllers

Η φόρμα θα στέλνει ένα πεδίο με `name="semester"`. Στη `doPost` του **`StudentFormController`** και του
**`StudentEditController`**, διαβάστε το και περάστε το στον constructor.

Υπόδειξη: είναι **ακριβώς** η ίδια περίπτωση με τον ΑΜ στο [15.2 του lab-form](lab-form.md#152-ο-αμ-στη-φόρμα-καταχώρησης):
έρχεται ως `String`, μπορεί να λείπει ή να μην είναι αριθμός, και ο constructor θέλει `int`. Η `parseIntOrNull`
υπάρχει ήδη και στους δύο controllers.

<details>
<summary><strong>Λύση βήματος 4</strong></summary>

**Αρχείο:** `src/main/java/gr/uniwa/ice/studentlab/controller/StudentFormController.java`, στη `doPost`:

```java
        Integer am = parseIntOrNull(request.getParameter("am"));
        Integer semester = parseIntOrNull(request.getParameter("semester"));
        Student student = new Student(
                trim(request.getParameter("name")),
                trim(request.getParameter("surname")),
                trim(request.getParameter("email")),
                am == null ? 0 : am,
                semester == null ? 0 : semester);
```

**Αρχείο:** `src/main/java/gr/uniwa/ice/studentlab/controller/StudentEditController.java`, στη `doPost`:

```java
        Student existing = findStudent(request);           // όπως πριν
        if (existing == null) {
            response.sendError(HttpServletResponse.SC_NOT_FOUND, "Δεν βρέθηκε ο φοιτητής.");
            return;
        }

        // 1. Νέο αντικείμενο με τις τιμές της φόρμας και τον ίδιο ΑΜ
        Integer semester = parseIntOrNull(request.getParameter("semester"));
        Student student = new Student(
                trim(request.getParameter("name")),
                trim(request.getParameter("surname")),
                trim(request.getParameter("email")),
                existing.getAm(),
                semester == null ? 0 : semester);

        // ... έλεγχος, update και redirect όπως πριν ...
```

- Ο ΑΜ έρχεται από τον **`existing`**, τον φοιτητή που βρήκε η `findStudent` στη βάση, και όχι από τη φόρμα: είναι
  το κλειδί και δεν αλλάζει. Το εξάμηνο, αντίθετα, έρχεται από τη **φόρμα**, όπως το όνομα, το επώνυμο και το email.
- Η `parseIntOrNull` επιστρέφει **`Integer`**, γιατί πρέπει να μπορεί να πει «δεν είναι αριθμός» (`null`). Ο
  constructor θέλει **`int`**, οπότε το `null` γίνεται `0`, και η `validate()` το απορρίπτει, όπως με τον ΑΜ.
- Ο έλεγχος 1–12 **δεν** μπαίνει στον controller. Ο controller μόνο μετατρέπει το κείμενο σε αριθμό. Αν η τιμή είναι
  σωστή, το αποφασίζει η `Student`.

</details>

### Βήμα 5: οι JSP

- **`student-form.jsp`**: νέο `<p>` με `<label>`, `<input name="semester">` και το μήνυμα λάθους του πεδίου. Η τιμή
  πρέπει να **μένει** στο πεδίο αν η φόρμα ξαναεμφανιστεί με λάθος.
- **`student-edit.jsp`**: το ίδιο, αλλά η τιμή έρχεται από τον φοιτητή και όχι από τις parameters. Ποια είναι η
  διαφορά ανάμεσα στο `${param.semester}` και στο `${student.semester}`, και ποιο χρειάζεται εδώ;
- **`student-list.jsp`**: νέα στήλη «Εξάμηνο» (και `<th>` και `<td>`).
- **`student-view.jsp`**: μια γραμμή «Εξάμηνο: ...».

<details>
<summary><strong>Λύση βήματος 5</strong></summary>

**Αρχείο:** `src/main/webapp/WEB-INF/views/student-form.jsp`, ένα ακόμη `<p>` πριν από το κουμπί:

```jsp
        <p>
            <label for="semester">Εξάμηνο:</label>
            <input type="text" id="semester" name="semester" value="<c:out value='${param.semester}'/>">
            <strong><c:out value="${errors.semester}"/></strong>
        </p>
```

**Αρχείο:** `src/main/webapp/WEB-INF/views/student-edit.jsp`, ένα ακόμη `<p>` πριν από το κουμπί:

```jsp
        <p>
            <label for="semester">Εξάμηνο:</label>
            <input type="text" id="semester" name="semester"
                   value="<c:out value='${pageContext.request.method == "POST" ? param.semester : student.semester}'/>">
            <strong><c:out value="${errors.semester}"/></strong>
        </p>
```

**Αρχείο:** `src/main/webapp/WEB-INF/views/student-list.jsp`, μία στήλη ακόμη στο τέλος:

```jsp
                    <th>Εξάμηνο</th>
                    ...
                        <td><c:out value="${student.semester}"/></td>
```

**Αρχείο:** `src/main/webapp/WEB-INF/views/student-view.jsp`, κάτω από το email:

```jsp
    <p>Εξάμηνο: <c:out value="${student.semester}"/></p>
```

- Στη φόρμα **καταχώρησης** η τιμή έρχεται από το `${param.semester}`: ό,τι έστειλε ο χρήστης στο POST.
- Στη φόρμα **επεξεργασίας** τα άλλα πεδία παίρνουν τιμή από το `${student...}`. Για το εξάμηνο όμως αυτό δεν
  αρκεί. Αν ο χρήστης γράψει `abc`, ο controller φτιάχνει `Student` με εξάμηνο `0` (ένα `int` δεν μπορεί να κρατήσει
  το `abc`), και η φόρμα θα ξαναεμφανιζόταν με `0` αντί για ό,τι έγραψε. Γι' αυτό:
  - στο **GET** (πρώτο άνοιγμα) δεν υπάρχουν parameters, οπότε δείχνουμε το `${student.semester}` από τη βάση,
  - στο **POST** με λάθη δείχνουμε το `${param.semester}`, δηλαδή ακριβώς το κείμενο που έστειλε ο χρήστης.

  Το `${pageContext.request.method}` είναι η `request.getMethod()`. Τα εξωτερικά εισαγωγικά είναι του `value="..."`
  του `<input>`, τα μεσαία του `<c:out value='...'>`, και τα εσωτερικά (`"POST"`) της EL. Τα `name`, `surname`,
  `email` δεν έχουν αυτό το πρόβλημα: είναι `String` και η `Student` κρατά ό,τι έγραψε ο χρήστης.
- Το `${student.semester}` καλεί την `getSemester()`. Το όνομα μετά την τελεία είναι το όνομα του getter χωρίς το
  `get` και με μικρό το πρώτο γράμμα.
- Το πεδίο είναι `type="text"` και όχι `type="number" min="1" max="12"`, ώστε να μπορείτε να δοκιμάσετε τον έλεγχο
  του **server**. Με `type="number"` ο browser θα σταματούσε το `abc` πριν φτάσει στον Tomcat. Είναι καλή ιδέα να
  το αλλάξετε **μετά** τη δοκιμή: ο έλεγχος του browser βοηθά τον χρήστη, αλλά δεν αντικαθιστά τη `validate()`.

</details>

### Πώς ελέγχετε ότι δουλεύει

**Clean and Build** και **Run**, και μετά:

1. Η λίστα έχει στήλη «Εξάμηνο», και οι δύο αρχικοί φοιτητές δείχνουν `1` (το `DEFAULT` του βήματος 1).
2. Καταχωρήστε φοιτητή με εξάμηνο `3`. Φαίνεται στη λίστα, και στη βάση: `SELECT * FROM students;`.
3. Καταχωρήστε φοιτητή με εξάμηνο `abc`, μετά `15`, μετά κενό: κάθε φορά βγαίνει «Το εξάμηνο πρέπει να είναι από 1
   έως 12.», και τα άλλα πεδία κρατούν ό,τι γράψατε.
4. Ανοίξτε έναν φοιτητή → **Επεξεργασία**. Το πεδίο έχει το τρέχον εξάμηνο. Αλλάξτε το σε `5` και αποθηκεύστε: η
   σελίδα του φοιτητή δείχνει `5`, και στη βάση `SELECT * FROM students WHERE am = ...;` επίσης.
   Ξανά **Επεξεργασία**, με εξάμηνο `abc`: βγαίνει το μήνυμα λάθους και το πεδίο δείχνει `abc`, όχι `0`.
5. Διαγράψτε τον φοιτητή του βήματος 2: δουλεύει όπως πριν.

**Αν κάτι δεν δουλεύει:**

| Τι βλέπετε | Πιθανή αιτία |
|------------|--------------|
| Compile error στο `new Student(...)` | Ο constructor θέλει πλέον 5 ορίσματα. Είναι τρία σημεία: `toStudent` και οι δύο `doPost`. |
| Σελίδα 500, `Unknown column 'semester' in 'field list'` | Δεν τρέξατε το `ALTER TABLE` του βήματος 1, ή το τρέξατε σε άλλη βάση. |
| Σελίδα 500, `Column 'semester' not found` | Η `toStudent` διαβάζει τη στήλη, αλλά το `SELECT` δεν τη ζητά. Ελέγξτε **και** τη `findAll` **και** τη `findByAm`. |
| Σελίδα 500, `No value specified for parameter 5` | Υπάρχουν 5 `?` στην εντολή αλλά λιγότερα `setXxx`. |
| Η επεξεργασία δεν αποθηκεύεται, χωρίς κανένα λάθος | Στο `UPDATE` το `am` δεν είναι στη θέση `5`. Το `WHERE am = ?` ψάχνει λάθος τιμή, δεν βρίσκει γραμμή, και το `executeUpdate()` επιστρέφει `0`. |
| Βγαίνει **πάντα** «Το εξάμηνο πρέπει να είναι από 1 έως 12.» | Το `getParameter("semester")` επιστρέφει `null`: το όνομα δεν ταιριάζει **ακριβώς** με το `name="semester"` της φόρμας. |
| Οι παλιοί φοιτητές έχουν εξάμηνο `0` και η επεξεργασία τους βγάζει λάθος | Το `ALTER TABLE` έγινε χωρίς `DEFAULT 1`. Διορθώστε με `UPDATE students SET semester = 1 WHERE semester = 0;`. |
| `PropertyNotFoundException: Property [semester] not found` | Λείπει ο getter ή δεν λέγεται ακριβώς `getSemester()`. |
| Μετά από λάθος, το πεδίο της φόρμας καταχώρησης αδειάζει | Στη `student-form.jsp` το `value` δεν έχει `${param.semester}`. |

> **Τι δείχνει η άσκηση:** στην [10.8](#108-τι-δεν-άλλαξε) αλλάξαμε τον **τρόπο αποθήκευσης** και άλλαξε **ένα**
> αρχείο. Εδώ αλλάξαμε **τα δεδομένα** και άλλαξαν **όλα** τα επίπεδα, γιατί κάθε επίπεδο έχει τη δική του δουλειά
> με το νέο πεδίο: η βάση το κρατά, η `Student` το μεταφέρει και το ελέγχει, το repository το μεταφράζει σε SQL, ο
> controller το διαβάζει από το request, η JSP το δείχνει. Ο διαχωρισμός σε επίπεδα δεν μειώνει τις αλλαγές
> παντού. Κάνει όμως **προβλέψιμο** το πού θα γίνει κάθε αλλαγή.

---

## 13. Επέκταση: μαθήματα, εγγραφές και βαθμοί

> **Από πού ξεκινάμε:** από την εφαρμογή όπως είναι στο τέλος της [ενότητας 11](#11-εκτέλεση-και-δοκιμή): το
> `StudentRepository` μιλά με τη MySQL και οι φοιτητές `21390001` και `21390002` υπάρχουν στη βάση. Η
> [εξάσκηση με το εξάμηνο](#εξάσκηση-ένα-νέο-πεδίο-εξάμηνο) **δεν** χρειάζεται (αν την κάνατε, δείτε τη σημείωση στο
> [13.4](#134-τα-repositories)).

Μέχρι τώρα η βάση έχει **έναν** πίνακα. Εδώ η εφαρμογή αποκτά:

- **μαθήματα**, που τα δημιουργεί ο χρήστης από μια φόρμα,
- **εγγραφές**: ένας φοιτητής γράφεται σε μαθήματα,
- **βαθμούς**: κάθε εγγραφή παίρνει, κάποια στιγμή, έναν βαθμό.

Στο [βήμα 17 του lab-form](lab-form.md#17-επέκταση-σχέση-πολλά-προς-πολλά-student--course) φτιάξαμε κάτι παρόμοιο
με λίστες στη μνήμη. Εδώ το φτιάχνουμε από την αρχή, με τη σειρά που ακολουθεί κανείς σε ένα πραγματικό project:
πρώτα **σχεδιάζουμε**, και μετά γράφουμε κώδικα, ένα επίπεδο τη φορά.

| #  | Επίπεδο           | Ερώτηση που απαντά                                 | Τι γράφουμε                                                  | Ενότητα |
|----|-------------------|----------------------------------------------------|--------------------------------------------------------------|---------|
| 1  | **class diagram** | ποιες οντότητες υπάρχουν και πώς σχετίζονται;      | σχέδιο, χωρίς κώδικα                                         | [13.1](#131-από-τις-απαιτήσεις-στο-class-diagram) |
| 2  | **πίνακες**       | πώς αποθηκεύονται στη βάση;                        | `CREATE TABLE courses`, `enrollments`                        | [13.2](#132-από-το-class-diagram-στους-πίνακες) |
| 3  | **model**         | πώς τις βλέπει η Java;                             | `Course`, `Enrollment`                                       | [13.3](#133-από-τους-πίνακες-στις-model-classes) |
| 4  | **repositories**  | πώς περνούν από τη Java στη βάση και πίσω;         | `CourseRepository`, `EnrollmentRepository`                   | [13.4](#134-τα-repositories) |
| 5  | **controllers**   | τι κάνει κάθε URL;                                 | `CourseListController`, `CourseFormController`, `CourseViewController`, αλλαγές στον `StudentViewController` | [13.5](#135-οι-controllers) |
| 6  | **JSP**           | τι βλέπει ο χρήστης;                               | `course-list.jsp`, `course-form.jsp`, `course-view.jsp`, αλλαγές στις `student-*.jsp` | [13.6](#136-οι-jsp) |

Η [13.7](#137-δοκιμή) δοκιμάζει όλα τα παραπάνω μαζί, και η [13.8](#138-κοινό-μενού-σε-όλες-τις-σελίδες-τα-jspf)
προσθέτει ένα κοινό μενού σε όλες τις σελίδες.

Κάθε βήμα χρησιμοποιεί **μόνο** ό,τι αποφασίστηκε στο προηγούμενο. Αν κάτι λείπει στο βήμα 4, το λάθος έγινε
συνήθως στο βήμα 1.

Τα URLs της εφαρμογής, στο τέλος της ενότητας:

| URL                             | Μέθοδος | Controller              | Τι κάνει                                                       |
|---------------------------------|---------|-------------------------|----------------------------------------------------------------|
| `/studentlab/courses`           | GET     | `CourseListController`  | λίστα μαθημάτων                                                |
| `/studentlab/courses/new`       | GET     | `CourseFormController`  | κενή φόρμα νέου μαθήματος                                      |
| `/studentlab/courses/new`       | POST    | `CourseFormController`  | αποθηκεύει το μάθημα και κάνει redirect στη σελίδα του         |
| `/studentlab/courses/3`         | GET     | `CourseViewController`  | το μάθημα, οι φοιτητές που είναι γραμμένοι και οι βαθμοί τους  |
| `/studentlab/courses/3`         | POST    | `CourseViewController`  | βαθμός σε έναν φοιτητή του μαθήματος                           |
| `/studentlab/students/21390001` | GET     | `StudentViewController` | + τα μαθήματα του φοιτητή, οι βαθμοί του και ο μέσος όρος      |
| `/studentlab/students/21390001` | POST    | `StudentViewController` | εγγραφή του φοιτητή σε μάθημα                                  |

Νέα και αλλαγμένα αρχεία:

```
src/main/
├── java/gr/uniwa/ice/studentlab/
│   ├── model/
│   │   ├── Course.java                       ΝΕΟ
│   │   └── Enrollment.java                   ΝΕΟ
│   ├── repository/
│   │   ├── CourseRepository.java             ΝΕΟ
│   │   └── EnrollmentRepository.java         ΝΕΟ
│   └── controller/
│       ├── CourseListController.java         ΝΕΟ   /courses
│       ├── CourseFormController.java         ΝΕΟ   /courses/new
│       ├── CourseViewController.java         ΝΕΟ   /courses/*
│       └── StudentViewController.java        ΑΛΛΑΖΕΙ: + μαθήματα, εγγραφή (doPost)
└── webapp/WEB-INF/views/
    ├── header.jspf                           ΝΕΟ   (13.8) κοινό <head> και μενού
    ├── footer.jspf                           ΝΕΟ   (13.8)
    ├── course-list.jsp                       ΝΕΟ
    ├── course-form.jsp                       ΝΕΟ
    ├── course-view.jsp                       ΝΕΟ
    ├── student-view.jsp                      ΑΛΛΑΖΕΙ: + μαθήματα, φόρμα εγγραφής
    ├── student-list.jsp                      ΑΛΛΑΖΕΙ: + link «Μαθήματα»
    └── ... (όλες οι JSP)                     ΑΛΛΑΖΟΥΝ (13.8): include header/footer
```

### 13.1 Από τις απαιτήσεις στο class diagram

Ξεκινάμε από μια περιγραφή σε απλά λόγια, όπως θα τη δίναμε σε κάποιον που δεν ξέρει προγραμματισμό:

> Η γραμματεία καταχωρεί **μαθήματα**. Κάθε μάθημα έχει **τίτλο** και **μονάδες ECTS**. Ένας **φοιτητής**
> **γράφεται** σε όσα μαθήματα θέλει, και σε κάθε μάθημα γράφονται πολλοί φοιτητές. Ο διδάσκων βάζει σε κάθε
> φοιτητή του μαθήματος έναν **βαθμό** από 0 έως 10. Μέχρι να μπει βαθμός, ο φοιτητής είναι απλώς γραμμένος.

Ένα **class diagram** (διάγραμμα κλάσεων, UML) δείχνει **ποιες** οντότητες υπάρχουν, **τι** ιδιότητες έχουν και
**πώς** σχετίζονται. Δεν δείχνει ούτε SQL ούτε Java: είναι το σχέδιο, πριν από τον κώδικα. Το φτιάχνουμε σε τρία
βήματα.

**Βήμα 1: οντότητες και ιδιότητες.** Τα **ουσιαστικά** της περιγραφής είναι υποψήφιες κλάσεις ή ιδιότητες:

| Ουσιαστικό  | Τι γίνεται                                                                                      |
|-------------|-------------------------------------------------------------------------------------------------|
| φοιτητής    | κλάση `Student`: υπάρχει ήδη                                                                    |
| μάθημα      | νέα κλάση `Course`                                                                              |
| τίτλος, ECTS | ιδιότητες του μαθήματος: `title`, `ects`                                                      |
| βαθμός      | ιδιότητα, αλλά **τίνος**; Το αφήνουμε για το βήμα 3.                                            |
| γραμματεία, διδάσκων | **χρήστες** της εφαρμογής, όχι δεδομένα που αποθηκεύουμε (δεν έχουμε login)            |

Κάθε οντότητα χρειάζεται μια **ταυτότητα**, ώστε να ξεχωρίζει από τις άλλες. Ο φοιτητής έχει τον ΑΜ. Το μάθημα δεν
έχει κάποιον «φυσικό» αριθμό, οπότε του δίνουμε έναν: το **`id`**, ένα **τεχνητό κλειδί** (δείτε τη σημείωση για το
`AUTO_INCREMENT` στην [ενότητα 4](#4-ο-πίνακας-students)).

**Βήμα 2: σχέσεις και πολλαπλότητα.** Το **ρήμα** «γράφεται» συνδέει φοιτητή και μάθημα. Για κάθε σχέση κάνουμε δύο
ερωτήσεις, μία από κάθε πλευρά:

- Ένας φοιτητής σε **πόσα** μαθήματα γράφεται; Σε κανένα, ένα ή πολλά: **`0..*`**.
- Σε ένα μάθημα **πόσοι** φοιτητές γράφονται; Κανένας, ένας ή πολλοί: **`0..*`**.

Η απάντηση γράφεται στα άκρα της γραμμής:

```mermaid
classDiagram
    direction LR
    class Student {
        int am
        String name
        String surname
        String email
    }
    class Course {
        int id
        String title
        int ects
    }
    Student "0..*" -- "0..*" Course : γράφεται σε
```

Και από τις δύο πλευρές «πολλά»: είναι μια σχέση **πολλά προς πολλά** (many‑to‑many).

**Βήμα 3: πού ανήκει ο βαθμός;** Δοκιμάζουμε κάθε θέση:

- Στη `Student`; Ένας φοιτητής έχει **πολλούς** βαθμούς, έναν για κάθε μάθημα. Ένα πεδίο `grade` δεν φτάνει.
- Στη `Course`; Ένα μάθημα έχει **πολλούς** βαθμούς, έναν για κάθε φοιτητή. Ούτε εδώ.
- Ο βαθμός ανήκει στο **ζεύγος** (φοιτητής, μάθημα): «ο φοιτητής 21390001 πήρε 8 **στο** μάθημα Βάσεις Δεδομένων».
  Δηλαδή ανήκει στην ίδια τη **σχέση** «γράφεται».

Όταν μια σχέση έχει δικές της ιδιότητες, τη μετατρέπουμε σε **κλάση**. Η εγγραφή γίνεται η κλάση **`Enrollment`**, και
η σχέση πολλά προς πολλά «σπάει» σε **δύο σχέσεις 1 προς πολλά**:

```mermaid
classDiagram
    direction LR
    class Student {
        int am
        String name
        String surname
        String email
    }
    class Enrollment {
        Integer grade
    }
    class Course {
        int id
        String title
        int ects
    }
    Student "1" -- "0..*" Enrollment : έχει
    Enrollment "0..*" -- "1" Course : αφορά
    note for Enrollment "μία εγγραφή για κάθε ζεύγος\n(φοιτητής, μάθημα)\ngrade: κενό μέχρι να μπει βαθμός"
```

Διαβάζουμε το διάγραμμα από κάθε πλευρά:

- κάθε **εγγραφή** ανήκει σε **ακριβώς έναν** φοιτητή (`1`) και αφορά **ακριβώς ένα** μάθημα (`1`),
- ένας **φοιτητής** έχει από καμία έως πολλές εγγραφές (`0..*`), και το ίδιο ένα **μάθημα**,
- ο ίδιος φοιτητής **δεν** γράφεται δύο φορές στο ίδιο μάθημα: για κάθε ζεύγος υπάρχει το πολύ **μία** εγγραφή,
- ο **`grade`** μπορεί να λείπει. Γι' αυτό είναι `Integer` και όχι `int`: το `null` σημαίνει «χωρίς βαθμό ακόμα».

> **Πού είναι το `studentAm` και το `courseId`;** Η `Enrollment` στο διάγραμμα έχει **μόνο** τον βαθμό. Το ποιος
> φοιτητής και ποιο μάθημα το λένε οι **γραμμές** (οι συσχετίσεις), όχι κάποια ιδιότητα. Τα κλειδιά που «δείχνουν» σε
> άλλη οντότητα (foreign keys) είναι λεπτομέρεια της **βάσης** και εμφανίζονται στο επόμενο βήμα. Στη Java, όπως θα
> δούμε στο 13.3, γίνονται **αναφορές σε αντικείμενα**.

Το διάγραμμα είναι πλέον ο «χάρτης» για όλα τα επόμενα βήματα. Κάθε στοιχείο του αντιστοιχεί σε κάτι συγκεκριμένο σε
κάθε επίπεδο:

| Στο class diagram                     | Στη βάση (13.2)                              | Στη Java (13.3)                               |
|---------------------------------------|----------------------------------------------|-----------------------------------------------|
| κλάση (`Course`)                      | πίνακας (`courses`)                          | κλάση (`Course`)                              |
| ιδιότητα (`title`)                    | στήλη (`title VARCHAR(200)`)                 | πεδίο και getter (`getTitle()`)               |
| ταυτότητα (`am`, `id`)                | `PRIMARY KEY`                                | πεδίο `int`                                   |
| ιδιότητα που μπορεί να λείπει (`grade`) | στήλη **χωρίς** `NOT NULL`                 | `Integer` (όχι `int`)                         |
| γραμμή «`1` ── `0..*`»                | `FOREIGN KEY` στον πίνακα της πλευράς «πολλά» | πεδίο‑αναφορά στην πλευρά «πολλά» (`Course course`) |
| «ένα ζεύγος, μία εγγραφή»             | `PRIMARY KEY (student_am, course_id)`        | έλεγχος στον controller πριν από την αποθήκευση |

### 13.2 Από το class diagram στους πίνακες

Ακολουθούμε τη στήλη «Στη βάση» του πίνακα: **μία κλάση, ένας πίνακας**. Ο `students` υπάρχει ήδη, οπότε
φτιάχνουμε τους `courses` και `enrollments`. Συνδεθείτε ως `studentlab` (`mysql -u studentlab -p studentlab`, όπως
στην [ενότητα 3](#3-δημιουργία-βάσης-και-χρήστη)) και τρέξτε:

```sql
-- Η κλάση Course
CREATE TABLE courses (
    id    INT          PRIMARY KEY AUTO_INCREMENT,
    title VARCHAR(200) NOT NULL,
    ects  INT          NOT NULL,
    CHECK (ects BETWEEN 1 AND 30)
);

-- Η κλάση Enrollment: οι δύο γραμμές του διαγράμματος γίνονται δύο foreign keys
CREATE TABLE enrollments (
    student_am INT NOT NULL,
    course_id  INT NOT NULL,
    grade      INT NULL,                -- NULL: γραμμένος, χωρίς βαθμό ακόμα

    PRIMARY KEY (student_am, course_id),
    FOREIGN KEY (student_am) REFERENCES students (am) ON DELETE CASCADE,
    FOREIGN KEY (course_id)  REFERENCES courses (id),
    CHECK (grade BETWEEN 0 AND 10)
);

-- Μερικά μαθήματα και εγγραφές για αρχή
INSERT INTO courses (title, ects) VALUES
    ('Προγραμματισμός Διαδικτύου', 6),
    ('Βάσεις Δεδομένων', 6),
    ('Αντικειμενοστρεφής Προγραμματισμός', 5),
    ('Δίκτυα Υπολογιστών', 5);

INSERT INTO enrollments (student_am, course_id, grade) VALUES
    (21390001, 1, 8),
    (21390001, 2, NULL),
    (21390002, 1, 6);

SELECT * FROM courses;
SELECT * FROM enrollments;
```

Το ίδιο σχέδιο, τώρα ως **διάγραμμα της βάσης** (ER diagram). Τα ονόματα είναι πλέον ονόματα πινάκων και στηλών:

```mermaid
erDiagram
    students ||--o{ enrollments : "έχει"
    courses  ||--o{ enrollments : "αφορά"
    students {
        INT am PK
        VARCHAR name
        VARCHAR surname
        VARCHAR email
    }
    enrollments {
        INT student_am PK, FK
        INT course_id PK, FK
        INT grade "NULL"
    }
    courses {
        INT id PK
        VARCHAR title
        INT ects
    }
```

Το `||--o{` διαβάζεται «ένα, και μόνο ένα» (`||`) προς «κανένα ή πολλά» (`o{`): είναι το `1` ── `0..*` του class
diagram.

**Τι κάνει κάθε γραμμή:**

- **`id INT PRIMARY KEY AUTO_INCREMENT`**: το τεχνητό κλειδί του μαθήματος. Στο `INSERT` **δεν** δίνουμε `id`· η MySQL
  βάζει μόνη της `1`, `2`, `3`, ... Τον αριθμό που έδωσε θα τον ζητήσουμε από τη Java στο 13.4.
- **`student_am` και `course_id`**: οι **γραμμές** του class diagram. Ένα foreign key μπαίνει πάντα στον πίνακα της
  πλευράς **«πολλά»**: πολλές εγγραφές δείχνουν στον ίδιο φοιτητή, οπότε η στήλη `student_am` είναι στις εγγραφές
  και όχι στους φοιτητές. Ο τύπος της πρέπει να είναι **ίδιος** με τη στήλη στην οποία δείχνει (`INT`, όπως το `am`).
- **`PRIMARY KEY (student_am, course_id)`**: ένα **σύνθετο κλειδί** (composite key), από **δύο** στήλες. Είναι ο
  κανόνας «μία εγγραφή για κάθε ζεύγος» του διαγράμματος: ο ίδιος φοιτητής μπορεί να εμφανίζεται σε πολλές γραμμές, και
  το ίδιο μάθημα, αλλά το **ζευγάρι** τους μόνο σε μία.
- **`FOREIGN KEY (student_am) REFERENCES students (am)`**: η βάση **δεν** δέχεται εγγραφή για φοιτητή που δεν υπάρχει.
  Ένας ΑΜ στο `student_am` πρέπει να υπάρχει στη στήλη `am` του `students`.
- **`ON DELETE CASCADE`**: όταν σβήνεται ένας φοιτητής, σβήνονται **αυτόματα** και οι εγγραφές του. Χωρίς αυτό, η
  διαγραφή ενός φοιτητή που έχει εγγραφές θα αποτύγχανε (η βάση δεν αφήνει εγγραφές που δείχνουν σε φοιτητή που δεν
  υπάρχει), και ο `StudentDeleteController` θα έβγαζε σελίδα 500.
- Το foreign key προς το `courses` **δεν** έχει `ON DELETE CASCADE`. Εξ ορισμού η βάση **αρνείται** να σβήσει ένα μάθημα
  που έχει εγγραφές: δεν θέλουμε να χαθούν βαθμοί επειδή κάποιος έσβησε κατά λάθος ένα μάθημα. Η επιλογή ανάμεσα σε
  «σβήσε και τα εξαρτημένα» και «μην αφήσεις να σβηστεί» είναι **απόφαση σχεδιασμού**, όχι λεπτομέρεια της SQL.
- **`grade INT NULL`** και **`CHECK (grade BETWEEN 0 AND 10)`**: ο βαθμός μπορεί να λείπει, αλλά αν υπάρχει, είναι
  0–10. Ένα `CHECK` απορρίπτει μια γραμμή μόνο όταν η συνθήκη είναι **ψευδής**· με `NULL` η σύγκριση δεν είναι ούτε
  αληθής ούτε ψευδής, οπότε το `NULL` περνά.
- Η **σειρά** των `CREATE TABLE` μετράει: ο `enrollments` δείχνει στον `courses`, οπότε ο `courses` πρέπει να
  υπάρχει πρώτα.

> Τα δύο `INSERT INTO enrollments` χρειάζονται τους φοιτητές `21390001` και `21390002`. Αν τους έχετε σβήσει, το
> `INSERT` αποτυγχάνει με `Cannot add or update a child row: a foreign key constraint fails`: το foreign key κάνει
> ακριβώς τη δουλειά του. Βάλτε τους ΑΜ φοιτητών που υπάρχουν στη δική σας βάση.

**Η βάση προστατεύει τα δεδομένα.** Πριν γράψουμε Java, δοκιμάστε στο `mysql>` τρεις εντολές που **πρέπει** να
αποτύχουν:

```sql
-- Φοιτητής που δεν υπάρχει → foreign key
INSERT INTO enrollments (student_am, course_id) VALUES (99999999, 1);

-- Δεύτερη εγγραφή του ίδιου φοιτητή στο ίδιο μάθημα → primary key
INSERT INTO enrollments (student_am, course_id) VALUES (21390001, 1);

-- Βαθμός εκτός ορίων → CHECK
UPDATE enrollments SET grade = 11 WHERE student_am = 21390002 AND course_id = 1;
```

Τα λάθη είναι, με τη σειρά, `Cannot add or update a child row: a foreign key constraint fails`,
`Duplicate entry '21390001-1' for key 'enrollments.PRIMARY'` και `Check constraint 'enrollments_chk_1' is violated`.
Όπως η `validate()` πίσω από τη φόρμα, οι κανόνες της βάσης είναι ο **τελευταίος** έλεγχος: ισχύουν όποιος κι αν
γράφει στη βάση, η εφαρμογή μας, κάποιος στο `mysql>` ή ένα άλλο πρόγραμμα.

**Οι ερωτήσεις που θα κάνει η εφαρμογή.** Πριν από τη Java, γράφουμε και δοκιμάζουμε την SQL εδώ, όπου βλέπουμε
αμέσως το αποτέλεσμα. Τα μαθήματα ενός φοιτητή, με τον βαθμό του στο καθένα:

```sql
SELECT c.id, c.title, c.ects, e.grade
FROM enrollments e
JOIN courses c ON c.id = e.course_id
WHERE e.student_am = 21390001
ORDER BY c.title;
```

Οι φοιτητές ενός μαθήματος, με τον βαθμό του καθενός:

```sql
SELECT s.am, s.name, s.surname, s.email, e.grade
FROM enrollments e
JOIN students s ON s.am = e.student_am
WHERE e.course_id = 1
ORDER BY s.surname, s.name;
```

Και ο μέσος όρος ενός φοιτητή:

```sql
SELECT AVG(grade) FROM enrollments WHERE student_am = 21390001;
```

- Το **`JOIN ... ON`** «κολλά» δίπλα σε κάθε εγγραφή τη γραμμή του πίνακα στην οποία δείχνει το foreign key της. Η
  εγγραφή έχει μόνο τον αριθμό `course_id = 2`· με το `JOIN` παίρνουμε στην ίδια γραμμή του αποτελέσματος και τον τίτλο
  «Βάσεις Δεδομένων». Είναι η γραμμή του διαγράμματος, «διαβασμένη» από τη μία άκρη στην άλλη.
- Τα **`e`**, **`c`**, **`s`** είναι σύντομα ονόματα (aliases) για τους πίνακες, ώστε να γράφουμε `c.title` αντί για
  `courses.title`. Χρειάζονται όταν δύο πίνακες έχουν στήλες με το ίδιο όνομα.
- Το **`AVG`** αγνοεί τα `NULL`. Ο `21390001` έχει `8` και ένα μάθημα χωρίς βαθμό, και ο μέσος όρος βγαίνει `8.0000`, όχι
  `4`. Αν ο φοιτητής δεν έχει **κανέναν** βαθμό, το `AVG` επιστρέφει `NULL`.

Αυτές οι τρεις εντολές θα μπουν, σχεδόν όπως είναι, στο repository.

### 13.3 Από τους πίνακες στις model classes

Τώρα η στήλη «Στη Java» του πίνακα του 13.1: **μία κλάση Java για κάθε κλάση του διαγράμματος**. Η `Student` υπάρχει ήδη
και **δεν αλλάζει**.

Στο package `gr.uniwa.ice.studentlab.model`, νέα κλάση `Course`:

**Αρχείο:** `src/main/java/gr/uniwa/ice/studentlab/model/Course.java`

```java
package gr.uniwa.ice.studentlab.model;

import java.util.LinkedHashMap;
import java.util.Map;

public class Course {

    private int id;          // το κλειδί: 0 για νέο μάθημα, μέχρι να του δώσει αριθμό η βάση
    private String title;
    private int ects;

    public Course(int id, String title, int ects) {
        this.id = id;
        this.title = title;
        this.ects = ects;
    }

    public int getId() {
        return id;
    }

    public String getTitle() {
        return title;
    }

    public int getEcts() {
        return ects;
    }

    public Map<String, String> validate() {
        Map<String, String> errors = new LinkedHashMap<>();

        if (title == null || title.isBlank()) {
            errors.put("title", "Ο τίτλος είναι υποχρεωτικός.");
        } else if (title.length() > 200) {
            errors.put("title", "Ο τίτλος μπορεί να έχει έως 200 χαρακτήρες.");
        }

        if (ects < 1 || ects > 30) {
            errors.put("ects", "Οι μονάδες ECTS πρέπει να είναι από 1 έως 30.");
        }

        return errors;
    }
}
```

Η `validate()` ελέγχει **τους ίδιους κανόνες** με τον πίνακα: `NOT NULL` → «υποχρεωτικός», `VARCHAR(200)` → «έως 200
χαρακτήρες», `CHECK (ects BETWEEN 1 AND 30)` → «από 1 έως 30». Οι κανόνες γράφονται δύο φορές επίτηδες: η `validate()`
δίνει στον χρήστη ένα κατανοητό μήνυμα δίπλα στο πεδίο, ενώ η βάση εγγυάται ότι κανένα λάθος δεν θα αποθηκευτεί, ακόμα
κι αν ξεχάσουμε κάπου την `validate()`.

Στο ίδιο package, νέα κλάση `Enrollment`:

**Αρχείο:** `src/main/java/gr/uniwa/ice/studentlab/model/Enrollment.java`

```java
package gr.uniwa.ice.studentlab.model;

import java.util.LinkedHashMap;
import java.util.Map;

public class Enrollment {

    private Student student;   // ποιος φοιτητής   ┐ μαζί: το κλειδί της εγγραφής
    private Course course;     // σε ποιο μάθημα   ┘
    private Integer grade;     // null: γραμμένος, αλλά χωρίς βαθμό ακόμα

    public Enrollment(Student student, Course course, Integer grade) {
        this.student = student;
        this.course = course;
        this.grade = grade;
    }

    public Student getStudent() {
        return student;
    }

    public Course getCourse() {
        return course;
    }

    public Integer getGrade() {
        return grade;
    }

    public Map<String, String> validate() {
        Map<String, String> errors = new LinkedHashMap<>();

        // Ο βαθμός μπορεί να λείπει (null). Αν όμως υπάρχει, πρέπει να είναι 0–10.
        if (grade != null && (grade < 0 || grade > 10)) {
            errors.put("grade", "Ο βαθμός πρέπει να είναι από 0 έως 10.");
        }

        return errors;
    }
}
```

**Αριθμός στη βάση, αντικείμενο στη Java.** Η ίδια γραμμή του διαγράμματος («η εγγραφή αφορά ένα μάθημα») γίνεται
κάτι διαφορετικό σε κάθε επίπεδο:

| Επίπεδο      | Η γραμμή «Enrollment ── Course» είναι...                                      |
|--------------|-------------------------------------------------------------------------------|
| class diagram | μια γραμμή με πολλαπλότητα `0..*` / `1`                                      |
| βάση         | μια στήλη `course_id INT` με τον **αριθμό** του μαθήματος (foreign key)        |
| Java         | ένα πεδίο `Course course` με **ολόκληρο** το αντικείμενο του μαθήματος         |

Με το αντικείμενο, η JSP γράφει απλώς `${enrollment.course.title}`: δεν χρειάζεται να ψάξει μόνη της ποιο μάθημα έχει
`id` 2. Η «μετάφραση» από αριθμό σε αντικείμενο είναι δουλειά του **repository**, με το `JOIN` του 13.2.

> **Γιατί όχι `List<Course>` μέσα στη `Student`;** Θα μπορούσαμε να βάλουμε στη `Student` ένα πεδίο
> `List<Enrollment> enrollments`. Τότε όμως **κάθε** φόρτωμα φοιτητή, ακόμα και για τη λίστα φοιτητών που δεν δείχνει
> μαθήματα, θα έπρεπε να φέρνει και τις εγγραφές του από τη βάση. Εδώ η σχέση είναι «μονόδρομη»: η `Enrollment`
> ξέρει τον φοιτητή της, ο φοιτητής όχι τις εγγραφές του. Τις εγγραφές ενός φοιτητή τις ζητάμε από το repository
> **μόνο** όταν τις χρειαζόμαστε. Έτσι η `Student`, το `StudentRepository` και όλες οι σελίδες του φοιτητή μένουν
> όπως ήταν.

### 13.4 Τα repositories

Ένα repository για κάθε πίνακα που γράφουμε. Κάθε μέθοδος είναι μία από τις εντολές SQL που δοκιμάσαμε στο 13.2,
με το **ίδιο σχήμα** που είδαμε στο [10.1](#101-ο-κώδικας): `?` για τις τιμές, try‑with‑resources, `SQLException` →
`RuntimeException`.

Στο package `gr.uniwa.ice.studentlab.repository`, νέα κλάση `CourseRepository`:

**Αρχείο:** `src/main/java/gr/uniwa/ice/studentlab/repository/CourseRepository.java`

```java
package gr.uniwa.ice.studentlab.repository;

import gr.uniwa.ice.studentlab.model.Course;
import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.sql.Statement;
import java.util.ArrayList;
import java.util.List;

public class CourseRepository {

    // INSERT νέου μαθήματος. Επιστρέφει το id που του έδωσε η βάση (AUTO_INCREMENT).
    public static int save(Course course) {
        String sql = "INSERT INTO courses (title, ects) VALUES (?, ?)";

        try (Connection conn = DatabaseConnection.getConnection();
             PreparedStatement ps = conn.prepareStatement(sql, Statement.RETURN_GENERATED_KEYS)) {

            ps.setString(1, course.getTitle());
            ps.setInt(2, course.getEcts());
            ps.executeUpdate();

            try (ResultSet keys = ps.getGeneratedKeys()) {
                keys.next();                // μία γραμμή, με μία στήλη: το νέο id
                return keys.getInt(1);
            }

        } catch (SQLException e) {
            throw new RuntimeException("Αποτυχία αποθήκευσης μαθήματος", e);
        }
    }

    public static List<Course> findAll() {
        String sql = "SELECT id, title, ects FROM courses ORDER BY title";
        List<Course> courses = new ArrayList<>();

        try (Connection conn = DatabaseConnection.getConnection();
             PreparedStatement ps = conn.prepareStatement(sql);
             ResultSet rs = ps.executeQuery()) {

            while (rs.next()) {
                courses.add(toCourse(rs));
            }

        } catch (SQLException e) {
            throw new RuntimeException("Αποτυχία ανάγνωσης μαθημάτων", e);
        }
        return courses;
    }

    // Το μάθημα με αυτό το id, ή null αν δεν υπάρχει
    public static Course findById(int id) {
        String sql = "SELECT id, title, ects FROM courses WHERE id = ?";

        try (Connection conn = DatabaseConnection.getConnection();
             PreparedStatement ps = conn.prepareStatement(sql)) {

            ps.setInt(1, id);
            try (ResultSet rs = ps.executeQuery()) {
                if (rs.next()) {
                    return toCourse(rs);
                }
                return null;
            }

        } catch (SQLException e) {
            throw new RuntimeException("Αποτυχία ανάγνωσης μαθήματος " + id, e);
        }
    }

    // Μία γραμμή του ResultSet → ένα αντικείμενο Course
    private static Course toCourse(ResultSet rs) throws SQLException {
        return new Course(rs.getInt("id"), rs.getString("title"), rs.getInt("ects"));
    }
}
```

Οι `findAll`, `findById` και `toCourse` είναι οι αντίστοιχες του `StudentRepository`. Νέο είναι μόνο το **id που
δίνει η βάση**:

- Το νέο μάθημα **δεν** έχει ακόμα `id` όταν το αποθηκεύουμε (ο controller το φτιάχνει με `0`). Τον αριθμό τον
  διαλέγει η MySQL στο `INSERT`.
- Με **`Statement.RETURN_GENERATED_KEYS`** στο `prepareStatement` ζητάμε από τον driver να κρατήσει τα κλειδιά που
  έφτιαξε η βάση. Μετά το `executeUpdate()`, η **`ps.getGeneratedKeys()`** τα δίνει ως ένα μικρό `ResultSet`, με μία
  γραμμή και μία στήλη. Το `getInt(1)` διαβάζει την **πρώτη** στήλη, χωρίς όνομα.
- Η `save` επιστρέφει αυτόν τον αριθμό, ώστε ο controller να κάνει redirect στη σελίδα του νέου μαθήματος
  (`/courses/5`). Αλλιώς δεν θα ήξερε ποιο είναι.

Στο ίδιο package, νέα κλάση `EnrollmentRepository`:

**Αρχείο:** `src/main/java/gr/uniwa/ice/studentlab/repository/EnrollmentRepository.java`

```java
package gr.uniwa.ice.studentlab.repository;

import gr.uniwa.ice.studentlab.model.Course;
import gr.uniwa.ice.studentlab.model.Enrollment;
import gr.uniwa.ice.studentlab.model.Student;
import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.sql.Types;
import java.util.ArrayList;
import java.util.List;

public class EnrollmentRepository {

    // INSERT: ο φοιτητής γράφεται στο μάθημα
    public static void save(Enrollment enrollment) {
        String sql = "INSERT INTO enrollments (student_am, course_id, grade) VALUES (?, ?, ?)";

        try (Connection conn = DatabaseConnection.getConnection();
             PreparedStatement ps = conn.prepareStatement(sql)) {

            ps.setInt(1, enrollment.getStudent().getAm());           // αντικείμενο → foreign key
            ps.setInt(2, enrollment.getCourse().getId());            // αντικείμενο → foreign key
            ps.setObject(3, enrollment.getGrade(), Types.INTEGER);   // null → NULL
            ps.executeUpdate();

        } catch (SQLException e) {
            throw new RuntimeException("Αποτυχία εγγραφής του φοιτητή " + enrollment.getStudent().getAm()
                    + " στο μάθημα " + enrollment.getCourse().getId(), e);
        }
    }

    // Είναι ο φοιτητής ήδη γραμμένος στο μάθημα;
    public static boolean exists(int studentAm, int courseId) {
        String sql = "SELECT 1 FROM enrollments WHERE student_am = ? AND course_id = ?";

        try (Connection conn = DatabaseConnection.getConnection();
             PreparedStatement ps = conn.prepareStatement(sql)) {

            ps.setInt(1, studentAm);
            ps.setInt(2, courseId);
            try (ResultSet rs = ps.executeQuery()) {
                return rs.next();           // υπάρχει γραμμή → είναι γραμμένος
            }

        } catch (SQLException e) {
            throw new RuntimeException("Αποτυχία ανάγνωσης εγγραφής", e);
        }
    }

    // Οι εγγραφές ενός φοιτητή, μαζί με τα μαθήματα (JOIN με τον courses)
    public static List<Enrollment> findByStudent(Student student) {
        String sql = """
                SELECT c.id, c.title, c.ects, e.grade
                FROM enrollments e
                JOIN courses c ON c.id = e.course_id
                WHERE e.student_am = ?
                ORDER BY c.title
                """;
        List<Enrollment> enrollments = new ArrayList<>();

        try (Connection conn = DatabaseConnection.getConnection();
             PreparedStatement ps = conn.prepareStatement(sql)) {

            ps.setInt(1, student.getAm());
            try (ResultSet rs = ps.executeQuery()) {
                while (rs.next()) {
                    Course course = new Course(rs.getInt("id"), rs.getString("title"), rs.getInt("ects"));
                    enrollments.add(new Enrollment(student, course, getGrade(rs)));
                }
            }

        } catch (SQLException e) {
            throw new RuntimeException("Αποτυχία ανάγνωσης εγγραφών του φοιτητή " + student.getAm(), e);
        }
        return enrollments;
    }

    // Οι εγγραφές ενός μαθήματος, μαζί με τους φοιτητές (JOIN με τον students)
    public static List<Enrollment> findByCourse(Course course) {
        String sql = """
                SELECT s.am, s.name, s.surname, s.email, e.grade
                FROM enrollments e
                JOIN students s ON s.am = e.student_am
                WHERE e.course_id = ?
                ORDER BY s.surname, s.name
                """;
        List<Enrollment> enrollments = new ArrayList<>();

        try (Connection conn = DatabaseConnection.getConnection();
             PreparedStatement ps = conn.prepareStatement(sql)) {

            ps.setInt(1, course.getId());
            try (ResultSet rs = ps.executeQuery()) {
                while (rs.next()) {
                    Student student = new Student(
                            rs.getString("name"),
                            rs.getString("surname"),
                            rs.getString("email"),
                            rs.getInt("am"));
                    enrollments.add(new Enrollment(student, course, getGrade(rs)));
                }
            }

        } catch (SQLException e) {
            throw new RuntimeException("Αποτυχία ανάγνωσης εγγραφών του μαθήματος " + course.getId(), e);
        }
        return enrollments;
    }

    // UPDATE του βαθμού μιας εγγραφής. Επιστρέφει false αν ο φοιτητής δεν είναι γραμμένος στο μάθημα.
    public static boolean updateGrade(Enrollment enrollment) {
        String sql = "UPDATE enrollments SET grade = ? WHERE student_am = ? AND course_id = ?";

        try (Connection conn = DatabaseConnection.getConnection();
             PreparedStatement ps = conn.prepareStatement(sql)) {

            ps.setObject(1, enrollment.getGrade(), Types.INTEGER);
            ps.setInt(2, enrollment.getStudent().getAm());
            ps.setInt(3, enrollment.getCourse().getId());
            return ps.executeUpdate() > 0;

        } catch (SQLException e) {
            throw new RuntimeException("Αποτυχία βαθμολόγησης του φοιτητή " + enrollment.getStudent().getAm(), e);
        }
    }

    // Ο μέσος όρος των βαθμών ενός φοιτητή, ή null αν δεν έχει κανέναν βαθμό
    public static Double averageGrade(int studentAm) {
        String sql = "SELECT AVG(grade) FROM enrollments WHERE student_am = ?";

        try (Connection conn = DatabaseConnection.getConnection();
             PreparedStatement ps = conn.prepareStatement(sql)) {

            ps.setInt(1, studentAm);
            try (ResultSet rs = ps.executeQuery()) {
                rs.next();                          // το AVG δίνει πάντα μία γραμμή
                double average = rs.getDouble(1);
                return rs.wasNull() ? null : average;
            }

        } catch (SQLException e) {
            throw new RuntimeException("Αποτυχία υπολογισμού μέσου όρου του φοιτητή " + studentAm, e);
        }
    }

    // Η στήλη grade της τρέχουσας γραμμής: Integer, με null για το NULL
    private static Integer getGrade(ResultSet rs) throws SQLException {
        return rs.getObject("grade", Integer.class);
    }
}
```

**Τι προσέχουμε:**

| Μέθοδος         | SQL                                      | Τι επιστρέφει |
|-----------------|------------------------------------------|---------------|
| `save`          | `INSERT INTO enrollments ...`            | τίποτα        |
| `exists`        | `SELECT 1 ... WHERE student_am = ? AND course_id = ?` | `true` αν βρέθηκε γραμμή |
| `findByStudent` | `SELECT ... JOIN courses ...`            | οι εγγραφές του φοιτητή, η καθεμιά με το μάθημά της |
| `findByCourse`  | `SELECT ... JOIN students ...`           | οι εγγραφές του μαθήματος, η καθεμιά με τον φοιτητή της |
| `updateGrade`   | `UPDATE enrollments SET grade = ? ...`   | `false` αν δεν υπάρχει η εγγραφή |
| `averageGrade`  | `SELECT AVG(grade) ...`                  | ο μέσος όρος, ή `null` |

- **Από αντικείμενο σε foreign key (γράψιμο).** Η `save` παίρνει μια `Enrollment` με **αντικείμενα** `Student` και
  `Course`, αλλά στη βάση γράφει μόνο τα **κλειδιά** τους: `getStudent().getAm()` και `getCourse().getId()`.
- **Από foreign key σε αντικείμενο (διάβασμα).** Η `findByStudent` κάνει το αντίστροφο. Το `JOIN` φέρνει στην ίδια
  γραμμή και τις στήλες του μαθήματος, και από αυτές φτιάχνουμε ένα `Course`. Τον φοιτητή **δεν** τον ξαναδιαβάζουμε:
  τον έχουμε ήδη (είναι η παράμετρος `student`), και τον βάζουμε σε κάθε εγγραφή. Η `findByCourse` είναι η ίδια ιδέα
  από την άλλη πλευρά της σχέσης: έχουμε το μάθημα και φτιάχνουμε τους φοιτητές.
- **Το `NULL` στη Java.** Η στήλη `grade` μπορεί να είναι `NULL`, και ένα `int` δεν μπορεί να είναι `null`:
  - **διάβασμα:** η `rs.getInt("grade")` για `NULL` επιστρέφει **`0`**, δηλαδή ο φοιτητής θα φαινόταν να έχει πάρει
    μηδέν. Η **`rs.getObject("grade", Integer.class)`** επιστρέφει `Integer`, και για `NULL` επιστρέφει `null`.
  - **γράψιμο:** η `ps.setInt(3, enrollment.getGrade())` με `null` σκάει με `NullPointerException`, γιατί η Java
    προσπαθεί να μετατρέψει το `null` σε `int`. Η **`ps.setObject(3, grade, Types.INTEGER)`** στέλνει `NULL` όταν το
    `grade` είναι `null`, αλλιώς τον αριθμό.
- **`AVG` και `wasNull()`.** Η `rs.getDouble(1)` επιστρέφει `double`, που κι αυτό δεν μπορεί να είναι `null`: για `NULL`
  δίνει `0.0`. Η **`rs.wasNull()`**, που καλείται **αμέσως μετά** το `getXxx`, λέει αν η τιμή που μόλις διαβάσαμε ήταν
  `NULL`. Έτσι ξεχωρίζουμε το «μέσος όρος 0» από το «κανένας βαθμός».
- **Ο μέσος όρος υπολογίζεται στη βάση.** Στο [βήμα 17 του lab-form](lab-form.md#174-ο-controller-της-σελίδας-του-φοιτητή)
  τον υπολογίζαμε στη Java, με ένα `for` που προσπερνούσε τα `null`. Εδώ η βάση κάνει ακριβώς το ίδιο με το `AVG`.
- **`"""` (text block).** Από τη Java 15, ένα κείμενο πολλών γραμμών γράφεται ανάμεσα σε `"""` και `"""`, χωρίς `+` και
  `\n`. Η SQL μένει ευανάγνωστη, όπως τη γράψαμε στο `mysql>`.
- **`SELECT 1`** στην `exists`: δεν μας ενδιαφέρει καμία στήλη, μόνο αν υπάρχει γραμμή. Ο αριθμός `1` είναι απλώς κάτι
  να επιστρέψει.

> **Κάνατε την εξάσκηση με το εξάμηνο;** Τότε ο constructor της `Student` έχει **πέντε** ορίσματα, και η
> `findByCourse` δεν κάνει compile. Προσθέστε `s.semester` στο `SELECT` και `rs.getInt("semester")` στο τέλος του
> `new Student(...)`, όπως στην `toStudent` του `StudentRepository`.

### 13.5 Οι controllers

Οι controllers δεν ξέρουν τίποτα για SQL: καλούν μόνο τα repositories του 13.4, με τον ίδιο τρόπο που ο
`StudentFormController` καλεί το `StudentRepository`.

**Η λίστα μαθημάτων.** Στο package `gr.uniwa.ice.studentlab.controller`, νέα κλάση `CourseListController`:

**Αρχείο:** `src/main/java/gr/uniwa/ice/studentlab/controller/CourseListController.java`

```java
package gr.uniwa.ice.studentlab.controller;

import gr.uniwa.ice.studentlab.repository.CourseRepository;
import jakarta.servlet.ServletException;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.HttpServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import java.io.IOException;

@WebServlet("/courses")
public class CourseListController extends HttpServlet {

    // GET /courses → όλα τα μαθήματα
    @Override
    protected void doGet(HttpServletRequest request, HttpServletResponse response)
            throws ServletException, IOException {

        request.setAttribute("courses", CourseRepository.findAll());
        request.getRequestDispatcher("/WEB-INF/views/course-list.jsp").forward(request, response);
    }
}
```

**Το νέο μάθημα.** Νέα κλάση `CourseFormController`. Είναι ο `StudentFormController`, για μαθήματα:

**Αρχείο:** `src/main/java/gr/uniwa/ice/studentlab/controller/CourseFormController.java`

```java
package gr.uniwa.ice.studentlab.controller;

import gr.uniwa.ice.studentlab.model.Course;
import gr.uniwa.ice.studentlab.repository.CourseRepository;
import jakarta.servlet.ServletException;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.HttpServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import java.io.IOException;
import java.util.Map;

@WebServlet("/courses/new")
public class CourseFormController extends HttpServlet {

    // GET /courses/new → η κενή φόρμα
    @Override
    protected void doGet(HttpServletRequest request, HttpServletResponse response)
            throws ServletException, IOException {
        request.getRequestDispatcher("/WEB-INF/views/course-form.jsp").forward(request, response);
    }

    // POST /courses/new → αποθήκευση του νέου μαθήματος
    @Override
    protected void doPost(HttpServletRequest request, HttpServletResponse response)
            throws ServletException, IOException {

        // 1. Νέο μάθημα: id 0, γιατί το id θα το δώσει η βάση
        Integer ects = parseIntOrNull(request.getParameter("ects"));
        Course course = new Course(
                0,
                trim(request.getParameter("title")),
                ects == null ? 0 : ects);

        // 2. Έλεγχος από την ίδια την Course
        Map<String, String> errors = course.validate();
        if (!errors.isEmpty()) {
            request.setAttribute("errors", errors);
            request.getRequestDispatcher("/WEB-INF/views/course-form.jsp").forward(request, response);
            return;
        }

        // 3. Αποθήκευση, και redirect στη σελίδα του νέου μαθήματος με το id που έδωσε η βάση
        int id = CourseRepository.save(course);
        response.sendRedirect(request.getContextPath() + "/courses/" + id);
    }

    // "6" → 6, ενώ null, "", "abc" → null
    private Integer parseIntOrNull(String value) {
        if (value == null) {
            return null;
        }
        try {
            return Integer.parseInt(value.trim());
        } catch (NumberFormatException e) {
            return null;
        }
    }

    // null → "" και κόψιμο κενών στην αρχή/τέλος
    private String trim(String value) {
        return value == null ? "" : value.trim();
    }
}
```

**Η σελίδα του μαθήματος και η βαθμολόγηση.** Νέα κλάση `CourseViewController`. Η σελίδα `/courses/3` δείχνει
τους φοιτητές του μαθήματος, και δίπλα σε κάθε φοιτητή μια μικρή φόρμα για τον βαθμό του. Κάθε φόρμα στέλνει POST στο
ίδιο URL, με τον ΑΜ του φοιτητή σε ένα κρυφό πεδίο:

**Αρχείο:** `src/main/java/gr/uniwa/ice/studentlab/controller/CourseViewController.java`

```java
package gr.uniwa.ice.studentlab.controller;

import gr.uniwa.ice.studentlab.model.Course;
import gr.uniwa.ice.studentlab.model.Enrollment;
import gr.uniwa.ice.studentlab.model.Student;
import gr.uniwa.ice.studentlab.repository.CourseRepository;
import gr.uniwa.ice.studentlab.repository.EnrollmentRepository;
import gr.uniwa.ice.studentlab.repository.StudentRepository;
import jakarta.servlet.ServletException;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.HttpServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import java.io.IOException;
import java.util.Map;

@WebServlet("/courses/*")
public class CourseViewController extends HttpServlet {

    // GET /courses/3 → το μάθημα και οι φοιτητές του
    @Override
    protected void doGet(HttpServletRequest request, HttpServletResponse response)
            throws ServletException, IOException {

        Course course = findCourse(request);
        if (course == null) {
            response.sendError(HttpServletResponse.SC_NOT_FOUND, "Δεν βρέθηκε το μάθημα.");
            return;
        }
        showPage(request, response, course);
    }

    // POST /courses/3 → βαθμός σε έναν φοιτητή του μαθήματος (am και grade από τη φόρμα)
    @Override
    protected void doPost(HttpServletRequest request, HttpServletResponse response)
            throws ServletException, IOException {

        Course course = findCourse(request);
        if (course == null) {
            response.sendError(HttpServletResponse.SC_NOT_FOUND, "Δεν βρέθηκε το μάθημα.");
            return;
        }

        // 1. Ποιος φοιτητής; Ο ΑΜ έρχεται από κρυφό πεδίο της φόρμας.
        Integer am = parseIntOrNull(request.getParameter("am"));
        Student student = (am == null) ? null : StudentRepository.findByAm(am);
        if (student == null) {
            response.sendError(HttpServletResponse.SC_BAD_REQUEST, "Άγνωστος φοιτητής.");
            return;
        }

        // 2. Η εγγραφή με τον νέο βαθμό, και έλεγχος
        Integer grade = parseIntOrNull(request.getParameter("grade"));
        Enrollment enrollment = new Enrollment(student, course, grade);
        Map<String, String> errors = enrollment.validate();
        if (grade == null) {
            errors.put("grade", "Ο βαθμός πρέπει να είναι ακέραιος αριθμός.");
        }

        if (!errors.isEmpty()) {
            request.setAttribute("errors", errors);
            showPage(request, response, course);
            return;
        }

        // 3. UPDATE. Αν δεν βρεθεί γραμμή, ο φοιτητής δεν είναι γραμμένος σε αυτό το μάθημα.
        if (!EnrollmentRepository.updateGrade(enrollment)) {
            response.sendError(HttpServletResponse.SC_BAD_REQUEST, "Ο φοιτητής δεν είναι γραμμένος σε αυτό το μάθημα.");
            return;
        }
        response.sendRedirect(request.getContextPath() + "/courses/" + course.getId());
    }

    // Βάζει στο request ό,τι χρειάζεται η JSP και κάνει forward
    private void showPage(HttpServletRequest request, HttpServletResponse response, Course course)
            throws ServletException, IOException {

        request.setAttribute("course", course);
        request.setAttribute("enrollments", EnrollmentRepository.findByCourse(course));
        request.getRequestDispatcher("/WEB-INF/views/course-view.jsp").forward(request, response);
    }

    // id από το path → μάθημα (ή null), όπως η findStudent του StudentViewController
    private Course findCourse(HttpServletRequest request) {
        String pathInfo = request.getPathInfo();
        String idText = (pathInfo == null) ? null : pathInfo.substring(1);   // "/3" → "3"
        Integer id = parseIntOrNull(idText);
        return (id == null) ? null : CourseRepository.findById(id);
    }

    // "3" → 3, ενώ null, "", "abc" → null
    private Integer parseIntOrNull(String value) {
        if (value == null) {
            return null;
        }
        try {
            return Integer.parseInt(value.trim());
        } catch (NumberFormatException e) {
            return null;
        }
    }
}
```

- **Τρία mappings, χωρίς σύγκρουση.** Το `/courses` και το `/courses/new` είναι **ακριβή** URLs και κερδίζουν το
  πρόθεμα `/courses/*`, ακριβώς όπως το `/students/new` και το `/students/*` (δείτε το
  [15.3 του lab-form](lab-form.md#153-ο-controller-της-προβολής-ο-αμ-μέσα-στο-url)). Στον `CourseViewController`
  φτάνουν μόνο τα `/courses/3`, `/courses/abc` κ.λπ.
- **Ο βαθμός είναι υποχρεωτικός εδώ, αλλά όχι στη `validate()`.** Στην εγγραφή ο βαθμός λείπει **νόμιμα** (`null`),
  οπότε η `validate()` της `Enrollment` δεν μπορεί να τον απαιτεί. Όταν όμως ο χρήστης πατά «Αποθήκευση βαθμού», ένα
  κενό πεδίο είναι λάθος. Ο κανόνας ισχύει μόνο σε αυτή την ενέργεια, οπότε μπαίνει στον controller αυτής της
  ενέργειας. Τον έλεγχο του εύρους (0–10) τον κάνει η `validate()`.
- **400 όταν ο ΑΜ είναι λάθος.** Ο ΑΜ έρχεται από **κρυφό** πεδίο, που ο χρήστης δεν το γράφει, και η σελίδα έχει
  φόρμα μόνο για τους φοιτητές που είναι γραμμένοι στο μάθημα. Αν ο ΑΜ δεν ανήκει σε φοιτητή, ή ο φοιτητής δεν είναι
  γραμμένος, κάποιος έφτιαξε το request μόνος του. Απαντάμε **400 Bad Request**: δεν υπάρχει γραμμή του πίνακα για να
  δείξουμε δίπλα της ένα μήνυμα.
- **Το `false` της `updateGrade`.** Το «δεν είναι γραμμένος» δεν το ελέγχουμε με ξεχωριστό `SELECT`. Το `UPDATE ...
  WHERE student_am = ? AND course_id = ?` δεν βρίσκει γραμμή και επιστρέφει `false`. Είναι ο ίδιος μηχανισμός με το
  404 του `StudentDeleteController` ([10.5](#105-executeupdate-πόσες-γραμμές-άλλαξαν)).

**Η σελίδα του φοιτητή και η εγγραφή.** Ο `StudentViewController` του βήματος 15 έχει μόνο `doGet`. Τώρα η σελίδα
`/students/21390001` δείχνει και τα μαθήματα του φοιτητή, και έχει μια φόρμα εγγραφής που στέλνει POST στο ίδιο URL.
Αντικαταστήστε **όλο** τον `StudentViewController` με:

**Αρχείο:** `src/main/java/gr/uniwa/ice/studentlab/controller/StudentViewController.java`

```java
package gr.uniwa.ice.studentlab.controller;

import gr.uniwa.ice.studentlab.model.Course;
import gr.uniwa.ice.studentlab.model.Enrollment;
import gr.uniwa.ice.studentlab.model.Student;
import gr.uniwa.ice.studentlab.repository.CourseRepository;
import gr.uniwa.ice.studentlab.repository.EnrollmentRepository;
import gr.uniwa.ice.studentlab.repository.StudentRepository;
import jakarta.servlet.ServletException;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.HttpServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import java.io.IOException;
import java.util.LinkedHashMap;
import java.util.Map;

@WebServlet("/students/*")
public class StudentViewController extends HttpServlet {

    // GET /students/21390001 → η σελίδα του φοιτητή, με τα μαθήματά του
    @Override
    protected void doGet(HttpServletRequest request, HttpServletResponse response)
            throws ServletException, IOException {

        Student student = findStudent(request);
        if (student == null) {
            response.sendError(HttpServletResponse.SC_NOT_FOUND, "Δεν βρέθηκε ο φοιτητής.");
            return;
        }
        showPage(request, response, student);
    }

    // POST /students/21390001 → εγγραφή του φοιτητή στο μάθημα courseId
    @Override
    protected void doPost(HttpServletRequest request, HttpServletResponse response)
            throws ServletException, IOException {

        Student student = findStudent(request);
        if (student == null) {
            response.sendError(HttpServletResponse.SC_NOT_FOUND, "Δεν βρέθηκε ο φοιτητής.");
            return;
        }

        // 1. Ποιο μάθημα; Το id έρχεται από το <select> της φόρμας.
        Integer courseId = parseIntOrNull(request.getParameter("courseId"));
        Course course = (courseId == null) ? null : CourseRepository.findById(courseId);

        // 2. Έλεγχοι που χρειάζονται τη βάση: υπάρχει το μάθημα; είναι ήδη γραμμένος;
        Map<String, String> errors = new LinkedHashMap<>();
        if (course == null) {
            errors.put("courseId", "Διαλέξτε ένα μάθημα από τη λίστα.");
        } else if (EnrollmentRepository.exists(student.getAm(), course.getId())) {
            errors.put("courseId", "Ο φοιτητής είναι ήδη γραμμένος σε αυτό το μάθημα.");
        }

        if (!errors.isEmpty()) {
            request.setAttribute("errors", errors);
            showPage(request, response, student);
            return;
        }

        // 3. Η εγγραφή, χωρίς βαθμό, και redirect πίσω στη σελίδα του φοιτητή (Post/Redirect/Get)
        EnrollmentRepository.save(new Enrollment(student, course, null));
        response.sendRedirect(request.getContextPath() + "/students/" + student.getAm());
    }

    // Βάζει στο request ό,τι χρειάζεται η JSP και κάνει forward
    private void showPage(HttpServletRequest request, HttpServletResponse response, Student student)
            throws ServletException, IOException {

        request.setAttribute("student", student);
        request.setAttribute("enrollments", EnrollmentRepository.findByStudent(student));
        request.setAttribute("average", EnrollmentRepository.averageGrade(student.getAm()));
        request.setAttribute("courses", CourseRepository.findAll());   // για το <select> της εγγραφής
        request.getRequestDispatcher("/WEB-INF/views/student-view.jsp").forward(request, response);
    }

    // ΑΜ από το path → φοιτητής (ή null): τα βήματα 1 και 2 της παλιάς doGet
    private Student findStudent(HttpServletRequest request) {
        String pathInfo = request.getPathInfo();
        String amText = (pathInfo == null) ? null : pathInfo.substring(1);   // "/21390001" → "21390001"
        Integer am = parseIntOrNull(amText);                                  // "21390001" → 21390001
        return (am == null) ? null : StudentRepository.findByAm(am);
    }

    // "21390001" → 21390001, ενώ null, "", "abc" → null
    private Integer parseIntOrNull(String value) {
        if (value == null) {
            return null;
        }
        try {
            return Integer.parseInt(value.trim());
        } catch (NumberFormatException e) {
            return null;
        }
    }
}
```

- Η **`findStudent`** κάνει ό,τι έκαναν τα βήματα 1 και 2 της παλιάς `doGet`. Τα χρειαζόμαστε πλέον και στο GET και
  στο POST, οπότε τα βγάζουμε σε μέθοδο. Η **`showPage`** χρησιμοποιείται κι αυτή από το GET και από το POST με λάθη,
  ώστε η σελίδα να έχει πάντα τα ίδια δεδομένα.
- Η **εγγραφή** φτιάχνεται με βαθμό `null`: ο φοιτητής μόλις γράφτηκε. Η `save` του repository γράφει `NULL` στη
  στήλη `grade`.
- Ο έλεγχος **«είναι ήδη γραμμένος;»** γίνεται με την `exists` **πριν** από το `INSERT`, όπως ο έλεγχος για διπλό ΑΜ
  στον `StudentFormController`. Αν ξεφύγει (δύο ταυτόχρονα requests), το `PRIMARY KEY (student_am, course_id)` της
  βάσης απορρίπτει τη δεύτερη εγγραφή.

### 13.6 Οι JSP

**Η λίστα μαθημάτων.** Δεξί κλικ στο `WEB-INF/views` → **New → JSP…** → `course-list`:

**Αρχείο:** `src/main/webapp/WEB-INF/views/course-list.jsp`

```jsp
<%@ page contentType="text/html; charset=UTF-8" pageEncoding="UTF-8" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>Μαθήματα</title>
</head>
<body>
    <h1>Μαθήματα</h1>

    <c:choose>
        <c:when test="${empty courses}">
            <p>Δεν υπάρχουν μαθήματα ακόμα.</p>
        </c:when>
        <c:otherwise>
            <table border="1">
                <tr>
                    <th>Τίτλος</th>
                    <th>ECTS</th>
                </tr>
                <c:forEach var="course" items="${courses}">
                    <tr>
                        <td>
                            <a href="${pageContext.request.contextPath}/courses/${course.id}">
                                <c:out value="${course.title}"/>
                            </a>
                        </td>
                        <td><c:out value="${course.ects}"/></td>
                    </tr>
                </c:forEach>
            </table>
        </c:otherwise>
    </c:choose>

    <p><a href="${pageContext.request.contextPath}/courses/new">Νέο μάθημα</a></p>
    <p><a href="${pageContext.request.contextPath}/students">Λίστα φοιτητών</a></p>
</body>
</html>
```

**Η φόρμα νέου μαθήματος.** Νέα JSP `course-form`, με την ίδια μορφή όπως η `student-form.jsp`:

**Αρχείο:** `src/main/webapp/WEB-INF/views/course-form.jsp`

```jsp
<%@ page contentType="text/html; charset=UTF-8" pageEncoding="UTF-8" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>Νέο μάθημα</title>
</head>
<body>
    <h1>Νέο μάθημα</h1>

    <c:if test="${not empty errors}">
        <p><strong>Διορθώστε τα λάθη της φόρμας.</strong></p>
    </c:if>

    <form method="post" action="${pageContext.request.contextPath}/courses/new">
        <p>
            <label for="title">Τίτλος:</label>
            <input type="text" id="title" name="title" value="<c:out value='${param.title}'/>">
            <strong><c:out value="${errors.title}"/></strong>
        </p>
        <p>
            <label for="ects">ECTS:</label>
            <input type="text" id="ects" name="ects" value="<c:out value='${param.ects}'/>">
            <strong><c:out value="${errors.ects}"/></strong>
        </p>
        <p>
            <button type="submit">Αποθήκευση</button>
        </p>
    </form>

    <p><a href="${pageContext.request.contextPath}/courses">Λίστα μαθημάτων</a></p>
</body>
</html>
```

**Η σελίδα του μαθήματος.** Νέα JSP `course-view`:

**Αρχείο:** `src/main/webapp/WEB-INF/views/course-view.jsp`

```jsp
<%@ page contentType="text/html; charset=UTF-8" pageEncoding="UTF-8" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>Μάθημα</title>
</head>
<body>
    <h1><c:out value="${course.title}"/></h1>
    <p>ECTS: <c:out value="${course.ects}"/></p>

    <h2>Φοιτητές και βαθμοί</h2>
    <c:choose>
        <c:when test="${empty enrollments}">
            <p>Κανένας φοιτητής δεν είναι γραμμένος ακόμα. Η εγγραφή γίνεται από τη σελίδα του φοιτητή.</p>
        </c:when>
        <c:otherwise>
            <table border="1">
                <tr>
                    <th>ΑΜ</th>
                    <th>Ονοματεπώνυμο</th>
                    <th>Βαθμός</th>
                </tr>
                <c:forEach var="e" items="${enrollments}">
                    <tr>
                        <td>
                            <a href="${pageContext.request.contextPath}/students/${e.student.am}">
                                <c:out value="${e.student.am}"/>
                            </a>
                        </td>
                        <td><c:out value="${e.student.surname}"/> <c:out value="${e.student.name}"/></td>
                        <td>
                            <form method="post" action="${pageContext.request.contextPath}/courses/${course.id}"
                                  style="display: inline">
                                <input type="hidden" name="am" value="${e.student.am}">
                                <input type="number" name="grade" min="0" max="10" placeholder="—"
                                       value="<c:out value='${e.grade}'/>">
                                <button type="submit">Αποθήκευση βαθμού</button>
                            </form>
                            <c:if test="${param.am == e.student.am}">
                                <strong><c:out value="${errors.grade}"/></strong>
                            </c:if>
                        </td>
                    </tr>
                </c:forEach>
            </table>
        </c:otherwise>
    </c:choose>

    <p><a href="${pageContext.request.contextPath}/courses">Λίστα μαθημάτων</a></p>
</body>
</html>
```

- **`${e.student.am}`, `${e.student.surname}`**: η EL «ακολουθεί» τις αναφορές: `e.getStudent().getAm()`. Αυτό
  κερδίσαμε με το πεδίο `Student student` στην `Enrollment` (13.3).
- **Μία φόρμα ανά φοιτητή.** Κάθε γραμμή του πίνακα έχει δική της φόρμα, με τον ΑΜ του φοιτητή στο κρυφό πεδίο `am`.
  Το μάθημα το λέει το URL της φόρμας (`/courses/3`), όπως ο ΑΜ στο URL της σελίδας του φοιτητή.
- **Το λάθος στη σωστή γραμμή.** Το μήνυμα έχει πάντα το κλειδί `grade`, για όποιον φοιτητή κι αν είναι. Το `<c:if>`
  το δείχνει μόνο στη γραμμή του φοιτητή του οποίου ο ΑΜ μόλις στάλθηκε (`${param.am}`).
- Αν η εγγραφή δεν έχει βαθμό, το `${e.grade}` είναι `null`, το πεδίο μένει κενό και φαίνεται το `placeholder` (`—`).

**Η σελίδα του φοιτητή.** Στη `student-view.jsp`, προσθέστε δεύτερο taglib στην αρχή του αρχείου, κάτω από το
`<%@ taglib prefix="c" ... %>`:

**Αρχείο:** `src/main/webapp/WEB-INF/views/student-view.jsp`

```jsp
<%@ taglib prefix="fmt" uri="jakarta.tags.fmt" %>
```

και, ανάμεσα στο `<div>` με την Επεξεργασία / Διαγραφή και στο link «Λίστα φοιτητών», προσθέστε:

```jsp
    <h2>Μαθήματα</h2>
    <c:choose>
        <c:when test="${empty enrollments}">
            <p>Δεν είναι γραμμένος σε κανένα μάθημα ακόμα.</p>
        </c:when>
        <c:otherwise>
            <table border="1">
                <tr>
                    <th>Μάθημα</th>
                    <th>ECTS</th>
                    <th>Βαθμός</th>
                </tr>
                <c:forEach var="e" items="${enrollments}">
                    <tr>
                        <td>
                            <a href="${pageContext.request.contextPath}/courses/${e.course.id}">
                                <c:out value="${e.course.title}"/>
                            </a>
                        </td>
                        <td><c:out value="${e.course.ects}"/></td>
                        <td><c:out value="${e.grade}" default="—"/></td>
                    </tr>
                </c:forEach>
            </table>
            <c:if test="${not empty average}">
                <p>Μέσος όρος: <fmt:formatNumber value="${average}" maxFractionDigits="2"/></p>
            </c:if>
        </c:otherwise>
    </c:choose>

    <h2>Εγγραφή σε μάθημα</h2>
    <form method="post" action="${pageContext.request.contextPath}/students/${student.am}">
        <label for="courseId">Μάθημα:</label>
        <select id="courseId" name="courseId">
            <option value="">-- επιλέξτε --</option>
            <c:forEach var="course" items="${courses}">
                <option value="${course.id}"><c:out value="${course.title}"/></option>
            </c:forEach>
        </select>
        <button type="submit">Εγγραφή</button>
        <strong><c:out value="${errors.courseId}"/></strong>
    </form>
```

- **`<c:out value="${e.grade}" default="—"/>`**: αν η τιμή είναι `null`, το `<c:out>` γράφει το `default`.
- **`<fmt:formatNumber>`** (βιβλιοθήκη `fmt` της JSTL, χωρίς νέα dependency): δείχνει τον μέσο όρο με το πολύ δύο
  δεκαδικά. Ο μέσος όρος εμφανίζεται μόνο αν υπάρχει (`not empty average`), δηλαδή αν η `averageGrade` δεν επέστρεψε
  `null`.
- **Το `<select>`** στέλνει την τιμή (`value`) του επιλεγμένου `<option>`, δηλαδή το **id** του μαθήματος, όχι τον
  τίτλο. Ο χρήστης βλέπει τίτλους, ο controller παίρνει κλειδιά. Αν δεν διαλέξει τίποτα, φτάνει `""`, η
  `parseIntOrNull` δίνει `null` και βγαίνει «Διαλέξτε ένα μάθημα από τη λίστα.».

**Ένα link προς τα μαθήματα.** Στη `student-list.jsp`, κάτω από το link «Νέος φοιτητής», προσθέστε:

**Αρχείο:** `src/main/webapp/WEB-INF/views/student-list.jsp`

```jsp
    <p><a href="${pageContext.request.contextPath}/courses">Μαθήματα</a></p>
```

### 13.7 Δοκιμή

Βεβαιωθείτε ότι τρέχει η MySQL και ότι υπάρχουν οι πίνακες του 13.2. **Clean and Build** και **Run**, και μετά:

1. Ανοίξτε <http://localhost:8080/studentlab/courses>. Βλέπετε τα τέσσερα μαθήματα του `INSERT`, ταξινομημένα με τον
   τίτλο.
2. **Νέο μάθημα** με τίτλο «Τεχνολογία Λογισμικού» και ECTS `5`. Μετά την αποθήκευση το URL γίνεται
   `/studentlab/courses/5`: το `5` είναι το `id` που έδωσε το `AUTO_INCREMENT`, και η σελίδα γράφει «Κανένας φοιτητής
   δεν είναι γραμμένος ακόμα.». Στη βάση: `SELECT * FROM courses;`.
3. Ξανά **Νέο μάθημα**: με κενό τίτλο, και με ECTS `abc`, μετά `40`. Κάθε φορά βγαίνει το μήνυμα δίπλα στο πεδίο, και
   το άλλο πεδίο κρατά ό,τι γράψατε.
4. Ανοίξτε τη σελίδα του φοιτητή <http://localhost:8080/studentlab/students/21390001>. Έχει τα δύο μαθήματα του
   `INSERT` του 13.2: στο ένα βαθμό `8`, στο άλλο `—`. Ο μέσος όρος είναι `8`: το μάθημα χωρίς βαθμό δεν μετράει.
5. Γράψτε τον στην «Τεχνολογία Λογισμικού». Εμφανίζεται στον πίνακα με `—`. Γράψτε τον **ξανά** στο ίδιο μάθημα: «Ο
   φοιτητής είναι ήδη γραμμένος σε αυτό το μάθημα.». Πατήστε **Εγγραφή** χωρίς μάθημα: «Διαλέξτε ένα μάθημα από τη
   λίστα.».
6. Πατήστε στο μάθημα «Τεχνολογία Λογισμικού». Ο φοιτητής `21390001` είναι στη λίστα. Βάλτε του `6` και πατήστε
   **Αποθήκευση βαθμού**. Γυρίστε στη σελίδα του φοιτητή: ο βαθμός είναι `6`, και ο μέσος όρος έγινε `7`.
7. Στη σελίδα του μαθήματος «Προγραμματισμός Διαδικτύου» είναι **δύο** φοιτητές, ο καθένας με τον δικό του βαθμό: αυτό
   είναι το «πολλά προς πολλά». Αλλάξτε τον βαθμό του ενός: ο βαθμός **αντικαθίσταται**, δεν προστίθεται δεύτερη
   γραμμή. Στη βάση: `SELECT * FROM enrollments;`.
8. Προσθέστε προσωρινά `novalidate` στη `<form>` του βαθμού (όπως στο [14.4 του lab-form](lab-form.md#144-δοκιμή-και-έλεγχος-στον-browser))
   και στείλτε `11`, και μετά κενό. Το μήνυμα εμφανίζεται **μόνο** στη γραμμή του φοιτητή που αλλάξατε.
9. Καταχωρήστε έναν νέο φοιτητή, γράψτε τον σε δύο μαθήματα, και μετά **διαγράψτε** τον. Στη βάση,
   `SELECT * FROM enrollments;`: οι εγγραφές του έφυγαν μαζί του (`ON DELETE CASCADE`).
10. Ανοίξτε <http://localhost:8080/studentlab/courses/999> και <http://localhost:8080/studentlab/courses/abc>: **404**.
11. Στο `mysql>`, δοκιμάστε να σβήσετε ένα μάθημα που έχει εγγραφές: `DELETE FROM courses WHERE id = 1;`. Η βάση
    αρνείται (`Cannot delete or update a parent row: a foreign key constraint fails`). Ένα μάθημα χωρίς εγγραφές,
    π.χ. το «Δίκτυα Υπολογιστών», σβήνεται κανονικά.

**Αν κάτι δεν δουλεύει:**

| Τι βλέπετε | Πιθανή αιτία |
|------------|--------------|
| `Failed to open the referenced table 'courses'` στο `CREATE TABLE enrollments` | Τρέξατε το `CREATE TABLE enrollments` πριν από το `CREATE TABLE courses`. |
| `Referencing column 'student_am' and referenced column 'am' in foreign key constraint ... are incompatible` | Η στήλη του foreign key δεν έχει τον **ίδιο τύπο** με τη στήλη στην οποία δείχνει (π.χ. `BIGINT` αντί για `INT`). |
| `Cannot add or update a child row: a foreign key constraint fails` στο `INSERT INTO enrollments` | Ο ΑΜ ή το `id` μαθήματος δεν υπάρχει. Ελέγξτε με `SELECT am FROM students;` και `SELECT id FROM courses;`. |
| Σελίδα 500 όταν διαγράφετε φοιτητή, `Cannot delete or update a parent row` | Το foreign key του `student_am` φτιάχτηκε χωρίς `ON DELETE CASCADE`. Το πιο απλό: `DROP TABLE enrollments;` και ξανά το `CREATE TABLE enrollments` (και τα `INSERT`) του 13.2. |
| Σελίδα 500, `Generated keys not requested` | Στη `save` του `CourseRepository` λείπει το `Statement.RETURN_GENERATED_KEYS` από το `prepareStatement`. |
| Μετά την αποθήκευση νέου μαθήματος, 404 στο `/courses/0` | Η `save` δεν επιστρέφει το `id` της βάσης, ή ο controller κάνει redirect με το `course.getId()` (που είναι `0`) αντί για αυτό που επέστρεψε η `save`. |
| `/courses/new` δίνει 404 «Δεν βρέθηκε το μάθημα.» | Το request έφτασε στον `CourseViewController`, γιατί το `@WebServlet` του `CourseFormController` δεν είναι ακριβώς `"/courses/new"`. |
| Τα μαθήματα χωρίς βαθμό δείχνουν `0` αντί για `—` | Διαβάζετε τον βαθμό με `rs.getInt("grade")`, που δίνει `0` για `NULL`. Χρησιμοποιήστε `rs.getObject("grade", Integer.class)`. |
| `NullPointerException` στην εγγραφή σε μάθημα | Στη `save` γράφετε `ps.setInt(3, enrollment.getGrade())`, και ο βαθμός είναι `null`. Χρησιμοποιήστε `ps.setObject(3, ..., Types.INTEGER)`. |
| Ο μέσος όρος φαίνεται `0` σε φοιτητή χωρίς βαθμούς | Λείπει το `rs.wasNull()` στην `averageGrade`. |
| `PropertyNotFoundException: Property [course] not found on type [...Enrollment]` | Λείπει ο getter `getCourse()` (ή `getStudent()`) από την `Enrollment`. |
| Σελίδα 500, `Check constraint 'enrollments_chk_1' is violated` | Ένας βαθμός εκτός 0–10 έφτασε στη βάση: η `validate()` δεν καλείται πριν από την `updateGrade`. Η βάση έπιασε το λάθος που ξέφυγε από τη Java. |

> **Τι δείχνει η ενότητα:** ξεκινήσαμε από **λόγια** και καταλήξαμε σε σελίδες, χωρίς να «μαντέψουμε» τίποτα στη
> διαδρομή. Το class diagram αποφάσισε ποιες κλάσεις υπάρχουν και πού ανήκει ο βαθμός. Από εκεί βγήκαν μηχανικά οι
> πίνακες (κλάση → πίνακας, γραμμή → foreign key, πολλά προς πολλά → ενδιάμεσος πίνακας), οι model classes, και οι
> μέθοδοι των repositories, που είναι οι ερωτήσεις SQL που δοκιμάσαμε πρώτα στο `mysql>`. Οι controllers και οι JSP
> απλώς συνδέουν αυτά τα κομμάτια με τα URLs.
>
> **Στην πράξη**, ένα ORM όπως το **JPA** (Hibernate) γράφει μόνο του μεγάλο μέρος των repositories: δηλώνουμε στην
> `Enrollment` ότι το πεδίο `Course course` είναι `@ManyToOne`, και το framework φτιάχνει το `JOIN` και το `Course`. Το
> σχέδιο όμως, και η απόφαση «ο βαθμός ανήκει στην εγγραφή», μένει δική μας δουλειά.

### 13.8 Κοινό μενού σε όλες τις σελίδες: τα `.jspf`

Η εφαρμογή έχει πλέον **επτά** JSP, και η πλοήγηση γίνεται με links σκόρπια στο κάτω μέρος κάθε σελίδας: από τη
λίστα φοιτητών πάμε στα μαθήματα, από τα μαθήματα πίσω στους φοιτητές, κ.ο.κ. Θέλουμε ένα **μενού** στην κορυφή
**κάθε** σελίδας, με τις ίδιες επιλογές παντού.

Ο αφελής τρόπος είναι να αντιγράψουμε το ίδιο `<nav>` σε επτά αρχεία. Τότε όμως, για να προσθέσουμε μια επιλογή στο
μενού, θα αλλάζαμε επτά αρχεία, και αργά ή γρήγορα κάποιο θα ξεχνιόταν. Επιπλέον, κάθε JSP επαναλαμβάνει ήδη το ίδιο
`<!DOCTYPE>`, `<head>` και `<meta charset>`. Τα κοινά κομμάτια τα βάζουμε σε **ένα** σημείο.

#### Τι είναι το `.jspf`

Ένα **`.jspf`** (*JSP fragment*) είναι ένα **κομμάτι** σελίδας, όχι ολόκληρη σελίδα. Δεν έχει νόημα μόνο του: π.χ.
ανοίγει ένα `<body>` που δεν το κλείνει. Μια κανονική JSP το «κολλάει» μέσα της με το directive **`include`**:

```jsp
<%@ include file="/WEB-INF/views/header.jspf" %>
```

Το `<%@ include %>` κάνει κυριολεκτικά **copy‑paste**: πριν ο Tomcat μετατρέψει τη JSP σε Servlet, βάζει το
περιεχόμενο του `.jspf` στη θέση της γραμμής `include`. Για τον Tomcat, η σελίδα και το fragment γίνονται **ένα**
αρχείο:

```mermaid
flowchart LR
    H["header.jspf<br/>&lt;!DOCTYPE&gt;, &lt;head&gt;, μενού"] --> P
    S["student-list.jsp<br/>μόνο το περιεχόμενο της σελίδας"] --> P
    F["footer.jspf<br/>&lt;/body&gt;&lt;/html&gt;"] --> P
    P["μία ενιαία JSP<br/>(copy‑paste)"] --> SV["Servlet"] --> HTML["HTML στον browser"]
```

- Η κατάληξη **`.jspf`** λέει ότι το αρχείο είναι κομμάτι. Ο Tomcat **δεν** το μεταφράζει μόνο του σε Servlet, και
  επειδή είναι μέσα στο **`WEB-INF/`**, δεν ανοίγει ούτε από τον browser.
- Επειδή γίνεται copy‑paste, οι «μεταβλητές» είναι **κοινές**: ό,τι ορίσει η σελίδα με `<c:set>` πριν από το
  `include` το βλέπει το fragment, και ό,τι ορίσει το fragment το βλέπει η σελίδα μετά. Έτσι κάθε σελίδα δίνει στο
  header τον **δικό της** τίτλο.

> Υπάρχει και το **`<jsp:include page="..."/>`** (action, όχι directive). Αυτό **δεν** κάνει copy‑paste: την ώρα
> του request καλεί το άλλο αρχείο σαν ξεχωριστή σελίδα και βάζει το αποτέλεσμά του στη θέση του. Τότε όμως οι
> μεταβλητές της σελίδας (page scope) **δεν** μοιράζονται. Για header και footer προτιμάμε το `<%@ include %>`.

#### Το header

Στο **Web Pages → WEB-INF → views**: δεξί κλικ → **New → Other… → Web → JSP** → όνομα `header`, και στο
**Options** επιλέξτε **Create as a JSP Segment** (έτσι το NetBeans δίνει κατάληξη `.jspf`). Σβήστε ό,τι έγραψε και
βάλτε:

**Αρχείο:** `src/main/webapp/WEB-INF/views/header.jspf`

```jsp
<%@ page pageEncoding="UTF-8" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<%-- ctx = το context path, δηλαδή "/studentlab". Μετά το include το έχει και η σελίδα. --%>
<c:set var="ctx" value="${pageContext.request.contextPath}"/>
<!DOCTYPE html>
<html lang="el">
<head>
    <meta charset="UTF-8">
    <title><c:out value="${pageTitle}"/> · Student Lab</title>
</head>
<body>
    <nav>
        <a href="${ctx}/"><strong>Student Lab</strong></a> |
        <a href="${ctx}/students">Φοιτητές</a> |
        <a href="${ctx}/students/new">Νέος φοιτητής</a> |
        <a href="${ctx}/courses">Μαθήματα</a> |
        <a href="${ctx}/courses/new">Νέο μάθημα</a>
    </nav>
    <hr>
```

#### Το footer

Με τον ίδιο τρόπο, `footer.jspf`:

**Αρχείο:** `src/main/webapp/WEB-INF/views/footer.jspf`

```jsp
<%@ page pageEncoding="UTF-8" %>
    <hr>
    <footer>Student Lab · Εργαστήριο Java Web</footer>
</body>
</html>
```

Το header ανοίγει τα `<html>` και `<body>`, και το footer τα κλείνει. Κανένα από τα δύο δεν είναι σωστό HTML μόνο
του· σωστό γίνεται μόνο όταν μπουν γύρω από μια σελίδα.

#### Οι σελίδες

Σε **κάθε** μία από τις επτά JSP του `WEB-INF/views` κάνουμε την ίδια αλλαγή. Π.χ. η `student-list.jsp` αρχίζει
τώρα έτσι:

```jsp
<%@ page contentType="text/html; charset=UTF-8" pageEncoding="UTF-8" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>Φοιτητές</title>
</head>
<body>
    <h1>Φοιτητές</h1>
```

Το κομμάτι από το `<!DOCTYPE html>` μέχρι και το `<body>` το αντικαθιστούμε με τον τίτλο και το `include`:

**Αρχείο:** `src/main/webapp/WEB-INF/views/student-list.jsp`

```jsp
<%@ page contentType="text/html; charset=UTF-8" pageEncoding="UTF-8" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<c:set var="pageTitle" value="Φοιτητές"/>
<%@ include file="/WEB-INF/views/header.jspf" %>
    <h1>Φοιτητές</h1>
```

και στο τέλος του αρχείου, το

```jsp
</body>
</html>
```

γίνεται

```jsp
<%@ include file="/WEB-INF/views/footer.jspf" %>
```

Ό,τι υπάρχει ανάμεσα (το `<h1>`, οι πίνακες, οι φόρμες) **δεν αλλάζει**. Ο τίτλος (`pageTitle`) κάθε σελίδας:

| Σελίδα              | `<c:set var="pageTitle" value="..."/>`         |
|---------------------|------------------------------------------------|
| `student-list.jsp`  | `Φοιτητές`                                     |
| `student-form.jsp`  | `Νέος φοιτητής`                                |
| `student-view.jsp`  | `${student.name} ${student.surname}`           |
| `student-edit.jsp`  | `Επεξεργασία φοιτητή`                          |
| `course-list.jsp`   | `Μαθήματα`                                     |
| `course-form.jsp`   | `Νέο μάθημα`                                   |
| `course-view.jsp`   | `${course.title}`                              |

Στη `student-view.jsp` και στη `course-view.jsp` ο τίτλος είναι **δυναμικός**: η καρτέλα του browser δείχνει π.χ.
«Γιώργος Παπαδόπουλος · Student Lab». Το header τον γράφει με `<c:out>`, οπότε είναι ασφαλής ακόμα κι αν το όνομα
περιέχει `<` ή `&`.

**Τι προσέχουμε:**

- **Η σειρά μετράει.** Το `<%@ taglib prefix="c" %>` πρέπει να είναι **πριν** από το `<c:set>`, και το `<c:set>`
  **πριν** από το `include`: το header γράφει τον τίτλο τη στιγμή που «εκτελείται», οπότε ο τίτλος πρέπει να υπάρχει
  ήδη. Στη `student-view.jsp`, το `<c:set>` μπαίνει κάτω και από το taglib `fmt`.
- **`pageEncoding="UTF-8"` σε κάθε αρχείο.** Το copy‑paste γίνεται αφού διαβαστεί κάθε αρχείο από τον δίσκο, και κάθε
  αρχείο διαβάζεται **ξεχωριστά**. Χωρίς το δικό του `pageEncoding`, τα ελληνικά του μενού θα έβγαιναν χαλασμένα.
- **Το `taglib c` και στο header.** Δεν είναι απαραίτητο, αφού η σελίδα το δηλώνει ήδη. Όμως έτσι το fragment
  στέκεται μόνο του και το NetBeans δεν το βγάζει λάθος. Δύο ίδιες δηλώσεις δεν πειράζουν.
- **Τα links στο κάτω μέρος των σελίδων** («Λίστα φοιτητών», «Μαθήματα» κ.λπ.) μπορούν να μείνουν ή να σβηστούν: το
  μενού κάνει πλέον την ίδια δουλειά.
- **Το `index.html` δεν αλλάζει.** Είναι στατικό HTML και όχι JSP, οπότε δεν μπορεί να κάνει `include`. Το μενού
  εμφανίζεται σε όλες τις σελίδες που περνούν από controller.

**Δοκιμή:** **Run**, και ανοίξτε <http://localhost:8080/studentlab/students>. Το μενού είναι στην κορυφή, και ο
τίτλος της καρτέλας είναι «Φοιτητές · Student Lab». Περάστε από όλες τις σελίδες μέσα από το μενού: φοιτητής,
επεξεργασία, μάθημα, νέο μάθημα. Το μενού είναι ίδιο παντού, και ο τίτλος της καρτέλας αλλάζει. Τέλος, προσθέστε μια
επιλογή στο `header.jspf` (π.χ. ένα link «Έλεγχος») και κάντε refresh: εμφανίζεται σε **όλες** τις σελίδες, με
αλλαγή σε **ένα** αρχείο. Μετά σβήστε την.

> **Ο κώδικας μέχρι εδώ:** αν θέλετε το project όπως είναι στο τέλος της ενότητας 13, κατεβάστε το
> **[studentlab-courses.zip](studentlab-courses.zip)**. Περιέχει ό,τι το [studentlab-db.zip](studentlab-db.zip), και
> επιπλέον τις `Course` και `Enrollment`, τα `CourseRepository` και `EnrollmentRepository`, τους τρεις controllers των
> μαθημάτων, τον νέο `StudentViewController`, τις τρεις JSP των μαθημάτων, τις αλλαγές στις `student-view.jsp` και
> `student-list.jsp`, και το κοινό μενού του 13.8 (`header.jspf`, `footer.jspf`). Την [εξάσκηση με το εξάμηνο](#εξάσκηση-ένα-νέο-πεδίο-εξάμηνο) **δεν** την περιέχει.
>
> Το ανοίγετε στο NetBeans όπως το [studentlab-step15.zip](studentlab-step15.zip) στην αρχή του lab. Για να τρέξει
> χρειάζεται, εκτός από τη βάση και τον πίνακα `students` ([ενότητες 3](#3-δημιουργία-βάσης-και-χρήστη) και
> [4](#4-ο-πίνακας-students)), και τους πίνακες `courses` και `enrollments` του
> [13.2](#132-από-το-class-diagram-στους-πίνακες).

---

## 14. Επέκταση: connection pool με DataSource

Η εφαρμογή δουλεύει, αλλά ο τρόπος που **ανοίγει** συνδέσεις (ενότητα 8) είναι κατάλληλος για εργαστήριο και όχι
για πραγματική εφαρμογή. Εδώ τον αλλάζουμε στον **ενδεδειγμένο** τρόπο για Tomcat: ένα **connection pool** που το
διαχειρίζεται ο ίδιος ο Tomcat και που η εφαρμογή το βρίσκει μέσω JNDI ως **`DataSource`**.

![Κόμικ σε 4 καρέ: χωρίς pool, ο Tomcat πετάει νέο σύρμα στη MySQL για κάθε μήνυμα και το κόβει μετά. Με pool, υπάρχουν μόνιμα σύρματα, διαλέγει ένα ελεύθερο και το αφήνει δεμένο για τον επόμενο](images/lab-db-pool-comic.svg)

Η ιδέα με μια εικόνα: η εφαρμογή και η MySQL είναι δύο ταράτσες, και μια **σύνδεση** είναι ένα σύρμα ανάμεσά τους.
Μέχρι τώρα, για **κάθε** μήνυμα πετούσαμε νέο σύρμα, περιμέναμε να το δέσει ο απέναντι (σύνδεση TCP και login),
στέλναμε, και μετά το κόβαμε (`close()`). Με ένα **pool**, μερικά σύρματα δένονται **μία φορά** στην αρχή και
μένουν εκεί. Κάθε request **δανείζεται** ένα ελεύθερο, και το `close()` απλώς το **επιστρέφει**, δεν το κόβει. Τα
επόμενα υποβήματα εξηγούν το ίδιο με όρους κώδικα.

### 14.1 Τι δεν πάει καλά με τον DriverManager

1. **Κάθε κλήση ανοίγει νέα σύνδεση.** Σύνδεση TCP, login στη MySQL, μία εντολή SQL, κλείσιμο. Μια καταχώρηση
   φοιτητή ανοίγει **δύο** συνδέσεις (`findByAm` και `save`). Το άνοιγμα συχνά κοστίζει περισσότερο από την ίδια την
   εντολή SQL.
2. **Δεν υπάρχει όριο.** Αν έρθουν 500 requests μαζί, ανοίγουν 500 συνδέσεις, και η MySQL (που δέχεται εξ ορισμού
   151) αρνείται τις υπόλοιπες με `Too many connections`.
3. **Κάθε `getConnection()` ξανακάνει όλη τη δουλειά:** `Class.forName` και τρία JNDI lookups.
4. **Ο driver φορτώνεται από την εφαρμογή.** Γράφεται στον `DriverManager`, που ανήκει σε όλη τη JVM και όχι στην
   εφαρμογή. Όταν η εφαρμογή σταματά (Stop, νέο deploy), ο Tomcat βγάζει στο log προειδοποιήσεις όπως
   `registered the JDBC driver [com.mysql.cj.jdbc.Driver] but failed to unregister it` και
   `appears to have started a thread named [mysql-cj-abandoned-connection-cleanup]`: η παλιά εφαρμογή δεν μπορεί να
   φύγει εντελώς από τη μνήμη (memory leak).

### 14.2 Τι είναι το connection pool

Ένα **pool** είναι ένα «απόθεμα» από **ανοιχτές** συνδέσεις, όπως τα ποδήλατα ενός σταθμού κοινόχρηστων ποδηλάτων:

- όταν η εφαρμογή θέλει σύνδεση, **δανείζεται** μια ανοιχτή από το pool, χωρίς νέο TCP και login,
- όταν τελειώσει, το **`close()` δεν κλείνει** τη σύνδεση· την **επιστρέφει** στο pool για το επόμενο request,
- το pool ανοίγει συνδέσεις μόνο όταν χρειάζεται, και **ποτέ περισσότερες** από ένα όριο. Αν όλες είναι δανεισμένες,
  το επόμενο request **περιμένει** να επιστραφεί κάποια, αντί να φορτώσει τη βάση.

Το pool το βλέπουμε μέσα από το interface **`javax.sql.DataSource`**, που έχει μία βασική μέθοδο:
`getConnection()`. Επειδή επιστρέφει κι αυτή ένα `Connection`, ο κώδικας του repository **δεν αλλάζει καθόλου**.
Αλλάζουν τρία πράγματα: ο driver και τα στοιχεία σύνδεσης πηγαίνουν στον **Tomcat** (φάκελος `lib/` και
`conf/server.xml`), το `context.xml` της εφαρμογής κρατά μόνο έναν σύνδεσμο προς το pool, και αλλάζει η
`DatabaseConnection`.

### 14.3 Ο driver πηγαίνει στον Tomcat

Το pool το φτιάχνει ο **Tomcat**, πριν ξεκινήσει η εφαρμογή, οπότε ο Tomcat πρέπει να «βλέπει» τον driver. Η
τεκμηρίωση του Tomcat ζητά το `.jar` του driver στον φάκελο **`lib/`** του Tomcat, όχι μέσα στο `.war`.

1. **Σταματήστε** τον Tomcat (**Services → Servers** → δεξί κλικ → **Stop**).
2. Αντιγράψτε το `mysql-connector-j-8.4.0.jar` στον φάκελο `lib` του Tomcat, π.χ. στο
   `~/opt/apache-tomcat-11.0.x/lib/`. Το `.jar` το έχει ήδη κατεβάσει το Maven στο
   `~/.m2/repository/com/mysql/mysql-connector-j/8.4.0/` (δείτε την [ενότητα 5](#5-η-βάση-μέσα-από-το-netbeans-προαιρετικό)).
3. Στο `pom.xml`, κάντε τη dependency του driver **`provided`**: τη χρειαζόμαστε πλέον μόνο για το compile, γιατί στο
   runtime τη δίνει ο Tomcat (όπως το `jakarta.servlet-api`):

   **Αρχείο:** `pom.xml`

   ```xml
       <!-- MySQL JDBC driver: provided, γιατί είναι πλέον στο lib/ του Tomcat -->
       <dependency>
         <groupId>com.mysql</groupId>
         <artifactId>mysql-connector-j</artifactId>
         <version>8.4.0</version>
         <scope>provided</scope>
       </dependency>
   ```

Ο φάκελος `lib/` διαβάζεται μόνο όταν **ξεκινά** ο Tomcat. Αν αντιγράψετε το `.jar` ενώ τρέχει, κάντε τον restart.

> Ο driver δεν πρέπει να είναι **και** στο `lib/` του Tomcat **και** στο `.war`: δύο αντίγραφα της ίδιας κλάσης σε
> διαφορετικούς classloaders δίνουν δυσνόητα λάθη. Γι' αυτό το `provided`.

### 14.4 Το pool και ο κωδικός στον Tomcat

Μέχρι τώρα ο κωδικός της βάσης ήταν στο `META-INF/context.xml`, δηλαδή **μέσα στο project**: ανεβαίνει στο git
και ταξιδεύει μέσα στο `.war` σε όποιον το πάρει (δείτε τη σημείωση της [7.1](#71-το-αρχείο)). Τώρα που το pool το
φτιάχνει ούτως ή άλλως ο **Tomcat**, η φυσική του θέση είναι στις ρυθμίσεις **του Tomcat**, μαζί με τον κωδικό. Η
εφαρμογή κρατά μόνο έναν **σύνδεσμο** με το όνομά του.

Ο διαχωρισμός είναι:

| Πού | Τι περιέχει | Ποιος το αλλάζει |
|-----|-------------|------------------|
| `conf/server.xml` του **Tomcat** | το pool: URL, χρήστης, **κωδικός**, όρια | ο διαχειριστής του server |
| `META-INF/context.xml` της **εφαρμογής** | μόνο «θέλω το pool `jdbc/studentlab`» | ο προγραμματιστής (ανεβαίνει στο git χωρίς πρόβλημα) |

**1. Το pool στο `server.xml`.** Σταματήστε τον Tomcat και ανοίξτε το `conf/server.xml` του (π.χ.
`~/opt/apache-tomcat-11.0.x/conf/server.xml`). Βρείτε το **`<GlobalNamingResources>`**, που έχει ήδη ένα `<Resource
name="UserDatabase" .../>`, και προσθέστε **μέσα** σε αυτό, κάτω από το υπάρχον:

**Αρχείο:** `conf/server.xml` (του Tomcat, **όχι** του project)

```xml
  <GlobalNamingResources>
    <Resource name="UserDatabase" ... />    <!-- υπάρχει ήδη: μην το αλλάξετε -->

    <!-- Ένα pool συνδέσεων για τη βάση studentlab. Ο κωδικός μένει στον server, όχι στο project. -->
    <Resource name="jdbc/studentlab" auth="Container" type="javax.sql.DataSource"
              driverClassName="com.mysql.cj.jdbc.Driver"
              url="jdbc:mysql://localhost:3306/studentlab?useSSL=false&amp;allowPublicKeyRetrieval=true&amp;serverTimezone=UTC"
              username="studentlab" password="studentlab123"
              maxTotal="10" maxIdle="5" maxWaitMillis="10000"/>
  </GlobalNamingResources>
```

> **Ποιο `server.xml`;** Στο NetBeans: **Services → Servers** → δεξί κλικ στον Tomcat → **Properties**. Το πεδίο
> **Catalina Base** δείχνει ποιον φάκελο χρησιμοποιεί. Αν είναι κενό, είναι ο φάκελος του Tomcat (**Server
> Location**). Αλλάξτε το `conf/server.xml` **εκείνου** του φακέλου.

> **Προσοχή: restart τον Tomcat.** Το `server.xml` διαβάζεται μόνο όταν **ξεκινά** ο Tomcat, όπως και ο φάκελος
> `lib/`. Το **Run** του NetBeans **δεν** αρκεί: αν ο Tomcat τρέχει ήδη, κάνει μόνο redeploy της εφαρμογής, και ο
> Tomcat δεν ξέρει για το νέο `<Resource>`. Το αποτέλεσμα είναι «Δεν βρέθηκε το DataSource jdbc/studentlab», ενώ όλα
> τα αρχεία είναι σωστά. Μετά από αλλαγή στο `server.xml`: **Services → Servers** → δεξί κλικ στον Tomcat →
> **Restart**.

**2. Ο σύνδεσμος στο `context.xml`.** Στο project, αντικαταστήστε τα τρία `<Environment>` με ένα
**`<ResourceLink>`**:

**Αρχείο:** `src/main/webapp/META-INF/context.xml`

```xml
<?xml version="1.0" encoding="UTF-8"?>
<Context path="/studentlab">

    <!-- Το pool jdbc/studentlab του Tomcat (server.xml), διαθέσιμο στην εφαρμογή ως java:comp/env/jdbc/studentlab -->
    <ResourceLink name="jdbc/studentlab" global="jdbc/studentlab" type="javax.sql.DataSource"/>

</Context>
```

- **`global`**: το όνομα του `<Resource>` στο `<GlobalNamingResources>` του `server.xml`.
- **`name`**: με ποιο όνομα το βλέπει η εφαρμογή, κάτω από το `java:comp/env`. Εδώ είναι το ίδιο, αλλά δεν είναι
  υποχρεωτικό.
- Στο project **δεν υπάρχει πλέον κανένας κωδικός**. Αν αύριο αλλάξει ο κωδικός ή η βάση πάει σε άλλο μηχάνημα,
  αλλάζει μόνο το `server.xml`, χωρίς νέο build.
- Τα resources του `<GlobalNamingResources>` **δεν** τα βλέπει αυτόματα κάθε εφαρμογή του Tomcat. Τα βλέπει μόνο
  όποια έχει `<ResourceLink>` γι' αυτά.

Τα attributes του `<Resource>`:

| Attribute                  | Τι σημαίνει |
|----------------------------|-------------|
| `name="jdbc/studentlab"`   | το όνομα στο JNDI. Κατά σύμβαση, τα `DataSource` μπαίνουν κάτω από το `jdbc/`. |
| `auth="Container"`         | τη σύνδεση στη βάση (με `username` / `password`) την κάνει ο Tomcat, όχι ο κώδικας. |
| `type="javax.sql.DataSource"` | τι αντικείμενο θα πάρει η εφαρμογή με το `lookup`. |
| `driverClassName`          | η κλάση του driver, η ίδια που γράφαμε στο `Class.forName`. Τη φορτώνει πλέον ο Tomcat. |
| `url`, `username`, `password` | ό,τι είχαμε στα τρία `<Environment>`. **Προσοχή:** εδώ λέγεται `username`, όχι `user`. |
| `maxTotal="10"`            | το πολύ 10 ανοιχτές συνδέσεις, όσα requests κι αν έρθουν. |
| `maxIdle="5"`              | το πολύ 5 συνδέσεις μένουν ανοιχτές χωρίς δουλειά· όσες περισσεύουν κλείνουν. |
| `maxWaitMillis="10000"`    | αν και οι 10 είναι δανεισμένες, ένα request περιμένει έως 10 δευτερόλεπτα· μετά παίρνει `SQLException`. |

Οι τιμές `10` / `5` είναι για εργαστήριο. Σε πραγματική εφαρμογή ρυθμίζονται ανάλογα με τον φόρτο και με το πόσες
συνδέσεις δέχεται η βάση.

> **Η «εύκολη» εκδοχή.** Το ίδιο `<Resource>` (με τα ίδια attributes) μπορεί να μπει και κατευθείαν στο
> `META-INF/context.xml`, στη θέση του `<ResourceLink>`, χωρίς καμία αλλαγή στο `server.xml`. Δουλεύει, και θα το
> δείτε σε πολλά παραδείγματα. Τότε όμως ο κωδικός ξαναγυρίζει μέσα στο project, δηλαδή ακριβώς στο πρόβλημα που
> λύνουμε εδώ. Ο κώδικας Java δεν αλλάζει σε καμία από τις δύο περιπτώσεις: βρίσκει πάντα το
> `java:comp/env/jdbc/studentlab`.

### 14.5 Η DatabaseConnection με DataSource

Αντικαταστήστε **όλη** την `DatabaseConnection`:

**Αρχείο:** `src/main/java/gr/uniwa/ice/studentlab/repository/DatabaseConnection.java`

```java
package gr.uniwa.ice.studentlab.repository;

import java.sql.Connection;
import java.sql.SQLException;
import javax.naming.InitialContext;
import javax.naming.NamingException;
import javax.sql.DataSource;

public class DatabaseConnection {

    // Το pool του Tomcat. Το βρίσκουμε μία φορά (την πρώτη) και το κρατάμε.
    private static DataSource dataSource;

    // «Δανείζεται» μια σύνδεση από το pool. Το close() την επιστρέφει στο pool.
    public static Connection getConnection() throws SQLException {
        return getDataSource().getConnection();
    }

    private static synchronized DataSource getDataSource() throws SQLException {
        if (dataSource == null) {
            try {
                dataSource = (DataSource) new InitialContext().lookup("java:comp/env/jdbc/studentlab");
            } catch (NamingException e) {
                throw new SQLException("Δεν βρέθηκε το DataSource jdbc/studentlab (context.xml ή server.xml)", e);
            }
        }
        return dataSource;
    }
}
```

**Πώς η `DatabaseConnection` βρίσκει το pool.** Το `lookup` δεν διαβάζει κανένα αρχείο. Ρωτά τον κατάλογο JNDI
(7.3), και τον κατάλογο τον έχει γεμίσει ο Tomcat από δύο αρχεία. Το **όνομα** `jdbc/studentlab` είναι ο «κρίκος»
που τα δένει:

![Η DatabaseConnection κάνει lookup του java:comp/env/jdbc/studentlab. Το name του ResourceLink στο context.xml ταιριάζει με το lookup, το global του ταιριάζει με το name του Resource στο server.xml του Tomcat, και ο Tomcat φτιάχνει από αυτό το pool συνδέσεων προς τη MySQL](images/lab-db-datasource-lookup.svg)

Βήμα‑βήμα, τι γίνεται και **πότε**:

1. **Όταν ξεκινά ο Tomcat**, διαβάζει το `server.xml` και καταχωρεί στον **global** κατάλογό του ένα `DataSource`
   με όνομα `jdbc/studentlab`. Ο global κατάλογος ανήκει στον Tomcat και δεν τον βλέπει απευθείας καμία εφαρμογή.
2. **Όταν ξεκινά η εφαρμογή** (deploy, Run), ο Tomcat διαβάζει το `context.xml` της. Το `<ResourceLink>` λέει: «στον
   ιδιωτικό χώρο αυτής της εφαρμογής (`java:comp/env`), κάτω από το όνομα `name`, βάλε το global resource με όνομα
   `global`».
3. **Στο πρώτο request**, η `getDataSource()` κάνει `lookup("java:comp/env/jdbc/studentlab")`: «στον χώρο της
   εφαρμογής, δώσε μου το `jdbc/studentlab`». Παίρνει το `DataSource` του βήματος 1 και το κρατά στο πεδίο
   `dataSource`.
4. **Σε κάθε `getConnection()`** μετά, η `DatabaseConnection` δεν ξαναρωτά το JNDI. Ζητά κατευθείαν από το
   `DataSource` μια σύνδεση του pool.

Τα ονόματα που πρέπει να ταιριάζουν **ακριβώς**:

| Εδώ | πρέπει να είναι ίδιο με | Αν δεν είναι |
|-----|------------------------|--------------|
| το κομμάτι μετά το `java:comp/env/` στο `lookup` | το **`name`** του `<ResourceLink>` | «Δεν βρέθηκε το DataSource» |
| το **`global`** του `<ResourceLink>` | το **`name`** του `<Resource>` στο `server.xml` | «Δεν βρέθηκε το DataSource» |

Σε σύγκριση με την [ενότητα 8](#8-η-κλάση-databaseconnection): εκεί η `DatabaseConnection` έβρισκε στο JNDI τρία
`String` (`DB_URL`, `DB_USER`, `DB_PASSWORD`) και άνοιγε μόνη της τη σύνδεση. Τώρα βρίσκει **ένα έτοιμο αντικείμενο**,
το `DataSource`, και δεν ξέρει ούτε το URL ούτε τον κωδικό. Τα ξέρει μόνο ο Tomcat.

**Τι άλλαξε:**

- **Ούτε `Class.forName` ούτε `DriverManager`.** Τον driver τον φορτώνει ο Tomcat, και τη σύνδεση την ανοίγει το pool.
- **Ένα lookup αντί για τρία, και μόνο την πρώτη φορά.** Το `"java:comp/env/jdbc/studentlab"` είναι ο ίδιος δρόμος με
  πριν (`lookup("java:comp/env")` και μετά `lookup("jdbc/studentlab")`), γραμμένος σε μία κλήση. Το `DataSource`
  κρατιέται σε ένα `static` πεδίο, οπότε οι επόμενες κλήσεις το βρίσκουν έτοιμο.
- **`synchronized`** στη `getDataSource()`: τα πρώτα requests μπορεί να έρθουν ταυτόχρονα, και το `if
  (dataSource == null)` πρέπει να το ελέγχει ένα νήμα τη φορά. Εδώ το `synchronized` είναι φθηνό: προστατεύει μόνο
  ένα lookup, όχι τη δουλειά με τη βάση.
- Η **υπογραφή** της `getConnection()` **έμεινε ίδια** (`public static Connection getConnection() throws
  SQLException`). Γι' αυτό το `StudentRepository` και ο `DbTestController` δεν αλλάζουν ούτε γραμμή, και το
  try‑with‑resources τους τώρα **επιστρέφει** τις συνδέσεις στο pool αντί να τις κλείνει.

Το ίδιο σχήμα ξαναβλέπουμε: άλλαξε ο τρόπος που ανοίγουν οι συνδέσεις, και άλλαξε **μόνο** η κλάση που είναι
υπεύθυνη για αυτό.

> **Αν ξεχάσετε ένα `close()`**, με τον `DriverManager` η σύνδεση έμενε ανοιχτή μέχρι να την κλείσει η MySQL. Με το
> pool είναι χειρότερα: η σύνδεση **δεν επιστρέφεται ποτέ**. Μετά από 10 τέτοια requests το pool είναι άδειο, και κάθε
> επόμενο request περιμένει 10 δευτερόλεπτα και αποτυγχάνει. Γι' αυτό το try‑with‑resources (10.2) είναι υποχρεωτικό.

### 14.6 Δοκιμή

1. Βεβαιωθείτε ότι το `.jar` είναι στο `lib/` του Tomcat και το `<Resource>` στο `conf/server.xml`, και κάντε
   **Clean and Build** και **Run** (ο Tomcat πρέπει να ξεκινήσει από την αρχή, βλ. 14.3 και 14.4).
2. Ανοίξτε <http://localhost:8080/studentlab/testdb>: «Επιτυχία!», όπως πριν. Αν δεν τον έχετε σβήσει, προσθέστε
   προσωρινά στον `DbTestController` τη γραμμή

   ```java
   out.println("<p>Κλάση σύνδεσης: " + conn.getClass().getName() + "</p>");
   ```

   Πριν από το pool έδειχνε μια κλάση της MySQL (`com.mysql.cj.jdbc.ConnectionImpl`). Τώρα δείχνει μια κλάση του pool
   του Tomcat (`org.apache.tomcat.dbcp...`): ένα «περιτύλιγμα» γύρω από τη σύνδεση της MySQL, του οποίου το `close()`
   την επιστρέφει στο pool.
3. Κάντε όλες τις δοκιμές της [ενότητας 11](#11-εκτέλεση-και-δοκιμή) (καταχώρηση, προβολή, επεξεργασία, διαγραφή).
   Δουλεύουν όπως πριν.
4. **Δείτε το pool από την πλευρά της MySQL.** Ανοίξτε τη λίστα φοιτητών 20 φορές (refresh) και τρέξτε ως `root`:

   ```sql
   SELECT ID, USER, HOST, COMMAND, TIME
   FROM information_schema.PROCESSLIST
   WHERE USER = 'studentlab';
   ```

   Βλέπετε μία ή δύο συνδέσεις σε κατάσταση `Sleep`: οι **ίδιες** συνδέσεις εξυπηρέτησαν και τα 20 requests, και
   μένουν ανοιχτές για τα επόμενα. Με τον `DriverManager`, μετά τα requests δεν έμενε καμία σύνδεση της εφαρμογής
   (ό,τι βλέπετε τότε στη λίστα είναι π.χ. η σύνδεση του NetBeans της ενότητας 5).
5. Σταματήστε τον Tomcat και δείτε το **Output**: οι προειδοποιήσεις για τον JDBC driver και το νήμα
   `mysql-cj-abandoned-connection-cleanup` (14.1) δεν εμφανίζονται πια.

> **Και χωρίς Tomcat;** Σε εφαρμογές που δεν τρέχουν σε Tomcat (ή όταν θέλουμε το pool μέσα στην εφαρμογή), η πιο
> διαδεδομένη βιβλιοθήκη pool είναι το **HikariCP**. Είναι κι αυτό ένα `DataSource`, οπότε ο υπόλοιπος κώδικας μένει
> ίδιος. Το Spring Boot, για παράδειγμα, το χρησιμοποιεί εξ ορισμού.

---

## Συχνά προβλήματα

Τα περισσότερα φαίνονται στη σελίδα `/testdb` ή στο **Output** του NetBeans (καρτέλα του Tomcat), στη γραμμή
`Caused by: ...`.

| Πρόβλημα | Αιτία / Λύση |
|----------|--------------|
| `Δεν βρέθηκε ο MySQL driver` / `ClassNotFoundException: com.mysql.cj.jdbc.Driver` | Λείπει η dependency από το `pom.xml` (βήμα 6), ή δεν έγινε **Clean and Build** μετά την προσθήκη της. |
| `No suitable driver found for jdbc:mysql://...` | Το URL δεν ξεκινά ακριβώς με `jdbc:mysql://`, ή λείπει το `Class.forName(...)` από την `DatabaseConnection`. |
| `Δεν βρέθηκε η ρύθμιση DB_URL στο context.xml` / `Name [DB_URL] is not bound in this Context` | Το `context.xml` δεν είναι στο `src/main/webapp/META-INF/`, ή το `name="..."` δεν ταιριάζει ακριβώς. Μετά από αλλαγή στο `context.xml` κάντε **Clean and Build** και **Run** (ή restart τον Tomcat): ο Tomcat το διαβάζει μόνο όταν ξεκινά η εφαρμογή. |
| Η εφαρμογή δεν ξεκινά, λάθος για το `context.xml` (`The reference to entity "allowPublicKeyRetrieval" must end with ';'`) | Γράψατε σκέτο `&` στο URL. Μέσα σε XML γράφεται `&amp;`. |
| `Communications link failure` | Ο MySQL server δεν τρέχει, ή ακούει σε άλλη θύρα / άλλο host από αυτά του `DB_URL`. Ελέγξτε το παράθυρο του `mysqld --console`. |
| `Access denied for user 'studentlab'@'localhost'` | Λάθος χρήστης ή κωδικός στο `context.xml`, ή ο χρήστης δεν φτιάχτηκε (βήμα 3). Δοκιμάστε `mysql -u studentlab -p studentlab` από τη γραμμή εντολών. |
| `Unknown database 'studentlab'` | Δεν τρέξατε το `CREATE DATABASE` (βήμα 3), ή το όνομα στο URL διαφέρει. |
| `Table 'studentlab.students' doesn't exist` | Δεν τρέξατε το `CREATE TABLE` (βήμα 4), ή το τρέξατε σε άλλη βάση. Στο `mysql>` γράψτε `USE studentlab;` πριν από το `CREATE TABLE`. |
| `Public Key Retrieval is not allowed` | Λείπει το `allowPublicKeyRetrieval=true` από το URL. |
| `Unknown column 'xxx' in 'field list'` | Λάθος όνομα στήλης στην εντολή SQL ή στο `rs.getString("...")`. Τα ονόματα πρέπει να ταιριάζουν με το `CREATE TABLE`. |
| `Duplicate entry '21390001' for key 'PRIMARY'` (σελίδα 500) | Έγινε `INSERT` με ΑΜ που υπάρχει ήδη. Η `findByAm` του controller το προλαβαίνει συνήθως· δείτε την [άσκηση 3](#ασκήσεις). |
| `Too many connections` | Κάπου ανοίγει `Connection` χωρίς να κλείνει. Κάθε `getConnection()` πρέπει να είναι μέσα σε `try (...)` (10.2). |
| Τα ελληνικά αποθηκεύονται ως `???` ή βγαίνει `Incorrect string value` | Η βάση ή ο πίνακας δεν είναι `utf8mb4`. Ξαναφτιάξτε τη βάση με το `CHARACTER SET utf8mb4` του βήματος 3. |
| `incompatible types: javax.naming.Context ...` ή άγνωστες μέθοδοι στο `Context` | Λάθος `import`. Πρέπει να είναι `import javax.naming.Context;`. |
| Στο Output, κατά το Stop/Redeploy: `...appears to have started a thread named [mysql-cj-abandoned-connection-cleanup]...` | Προειδοποίηση του Tomcat: ο driver φορτώθηκε από την εφαρμογή (μαζί με ένα `registered the JDBC driver ... but failed to unregister it`). Δεν επηρεάζει τη λειτουργία της εφαρμογής στο εργαστήριο· με το pool του [βήματος 14](#14-επέκταση-connection-pool-με-datasource) δεν εμφανίζεται. |
| (Βήμα 14) `ClassNotFoundException: com.mysql.cj.jdbc.Driver` στη δημιουργία του pool, ή `Cannot load JDBC driver class` | Το `.jar` του driver δεν είναι στο `lib/` του Tomcat, ή μπήκε εκεί ενώ ο Tomcat έτρεχε. Σταματήστε τον Tomcat, ελέγξτε τον φάκελο και ξεκινήστε τον ξανά. |
| (Βήμα 14) `Cannot create JDBC driver of class '' for connect URL 'null'` | Το pool δημιουργήθηκε χωρίς τα attributes του: λάθος στο `<Resource>` (π.χ. `driverClassName` ή `url` γραμμένα αλλιώς). |
| (Βήμα 14) `Cannot create PoolableConnectionFactory (Access denied for user '...'@'localhost')`, με το όνομα του **δικού σας λογαριασμού** στον υπολογιστή αντί για `studentlab` | Στο `<Resource>` γράψατε `user="..."` αντί για `username="..."`. Ο Tomcat αγνοεί το `user`, και ο driver στέλνει το όνομα του χρήστη του λειτουργικού. |
| (Βήμα 14) `Δεν βρέθηκε το DataSource jdbc/studentlab` | **Πιο συχνή αιτία:** αλλάξατε το `server.xml` ενώ ο Tomcat έτρεχε, και πατήσατε μόνο Run. Κάντε **Restart** τον Tomcat (Services → Servers). Αλλιώς: λείπει το `<ResourceLink>` από το `context.xml` ή το `name` του δεν είναι ακριβώς `jdbc/studentlab`. Ή το `global` του δεν ταιριάζει με το `name` του `<Resource>` στο `server.xml`. Ή αλλάξατε άλλο `server.xml` από αυτό που χρησιμοποιεί ο Tomcat (δείτε το **Catalina Base**, 14.4). Μετά από κάθε αλλαγή: restart τον Tomcat και Clean and Build + Run. |
| (Βήμα 14) Ο Tomcat δεν ξεκινά καθόλου μετά την αλλαγή στο `server.xml` | Λάθος XML: συνήθως σκέτο `&` αντί για `&amp;` στο URL, ή το `<Resource>` μπήκε έξω από το `<GlobalNamingResources>`. Το ακριβές λάθος είναι στο Output ή στο `logs/catalina.*.log`. |
| (Βήμα 14) Τα requests «κολλάνε» για 10 δευτερόλεπτα και μετά: `Cannot get a connection, pool error Timeout waiting for idle object` | Το pool άδειασε: κάπου μια σύνδεση δεν κλείνει, οπότε δεν επιστρέφεται ποτέ. Ελέγξτε ότι **κάθε** `getConnection()` είναι μέσα σε `try (...)`. |

---

## Ασκήσεις

1. **Πλήθος φοιτητών με SQL.** Προσθέστε στο `StudentRepository` μια μέθοδο `count()` που εκτελεί
   `SELECT COUNT(*) FROM students` και επιστρέφει `int` (υπόδειξη: `rs.getInt(1)`, η πρώτη στήλη). Εμφανίστε το
   πλήθος πάνω από τον πίνακα της λίστας. Γιατί είναι καλύτερο από το `${students.size()}` όταν οι φοιτητές είναι
   πολλές χιλιάδες;
2. **Αναζήτηση με επώνυμο.** Λύστε την [άσκηση 3 του lab-form](lab-form.md#ασκήσεις) (`/students/search?surname=...`)
   με μια μέθοδο `findBySurname(String surname)` στο repository. Χρησιμοποιήστε `PreparedStatement`. Κάντε την
   αναζήτηση να βρίσκει και **μέρος** του επωνύμου με `WHERE surname LIKE ?` και `ps.setString(1, "%" + surname + "%")`.
   Δοκιμάστε στο πεδίο αναζήτησης το `' OR '1'='1` και επιβεβαιώστε ότι δεν επιστρέφονται όλοι οι φοιτητές.
3. **Διπλός ΑΜ από τη βάση.** Ο έλεγχος του 15.2 (`findByAm` και μετά `save`) έχει ένα μικρό «παράθυρο»: αν δύο
   χρήστες καταχωρήσουν τον ίδιο ΑΜ σχεδόν ταυτόχρονα, περνούν και οι δύο τον έλεγχο, και το δεύτερο `INSERT`
   αποτυγχάνει με `Duplicate entry` (σελίδα 500). Το primary key της βάσης είναι ο **τελικός** έλεγχος. Κάντε τη
   `save` να πιάνει το `java.sql.SQLIntegrityConstraintViolationException` (υποκλάση του `SQLException`) και να
   επιστρέφει `false`, και τον controller να δείχνει τότε το μήνυμα «Υπάρχει ήδη φοιτητής με αυτόν τον ΑΜ.».
4. **Μοναδικό email.** Λύστε την [άσκηση 2 του lab-form](lab-form.md#ασκήσεις) (δύο φοιτητές δεν έχουν το ίδιο
   email) με δύο τρόπους: (α) με μια `existsByEmail` στο repository, (β) στη βάση, με
   `ALTER TABLE students ADD CONSTRAINT uq_students_email UNIQUE (email);`. Τι γίνεται αν κάνετε μόνο το (β);
5. **(Μετά το βήμα 14) Ένα pool που αδειάζει.** Στο `<Resource>` του `server.xml` (14.4) βάλτε `maxTotal="2"` και `maxWaitMillis="3000"`, και κάντε restart τον Tomcat.
   Στη `findAll` του `StudentRepository`, βγάλτε **προσωρινά** τη σύνδεση από το try‑with‑resources, ώστε να μην
   κλείνει ποτέ:

   ```java
   Connection conn = DatabaseConnection.getConnection();   // ΛΑΘΟΣ: δεν επιστρέφεται στο pool
   try (PreparedStatement ps = conn.prepareStatement(sql);
        ResultSet rs = ps.executeQuery()) {
   ```

   Ανοίξτε τη λίστα φοιτητών τρεις φορές. Τι γίνεται στην τρίτη, και γιατί αργεί 3 δευτερόλεπτα; Τι λέει το
   `Caused by` στο Output; Τι δείχνει το `PROCESSLIST` της 14.6; Επαναφέρετε τον κώδικα και τις τιμές όταν τελειώσετε.
6. **Ημερομηνία καταχώρησης.** Προσθέστε στον πίνακα μια στήλη
   `created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP` (με `ALTER TABLE`). Το `INSERT` **δεν** αλλάζει, γιατί την τιμή
   τη βάζει η ίδια η βάση. Προσθέστε στη `Student` ένα πεδίο `java.time.LocalDateTime createdAt` και έναν **δεύτερο**
   constructor με ένα όρισμα παραπάνω (ώστε οι controllers, που καλούν τον υπάρχοντα constructor, να μην αλλάξουν), διαβάστε το στην
   `toStudent` με `rs.getObject("created_at", LocalDateTime.class)` και εμφανίστε το στη σελίδα του φοιτητή.
7. **(Μετά το βήμα 13) Σταθμισμένος μέσος όρος.** Ο μέσος όρος του 13.4 μετρά όλα τα μαθήματα το ίδιο. Στο
   πανεπιστήμιο κάθε βαθμός μετρά ανάλογα με τις μονάδες ECTS του μαθήματος. Γράψτε μια
   `weightedAverageGrade(int studentAm)` με `SELECT SUM(e.grade * c.ects) / SUM(c.ects)` και `JOIN` με τον `courses`,
   και εμφανίστε την κάτω από τον απλό μέσο όρο. Δοκιμάστε την σε φοιτητή που έχει και μάθημα **χωρίς** βαθμό: γιατί
   χρειάζεται `WHERE e.grade IS NOT NULL`, ενώ το `AVG` δεν το χρειαζόταν;
8. **(Μετά το βήμα 13) Απεγγραφή.** Προσθέστε σε κάθε γραμμή του πίνακα μαθημάτων της σελίδας του φοιτητή ένα κουμπί
   «Απεγγραφή», σε φόρμα με POST, όπως η διαγραφή φοιτητή. Χρειάζεστε μια `delete(int studentAm, int courseId)` στο
   `EnrollmentRepository` (`DELETE ... WHERE student_am = ? AND course_id = ?`) και έναν νέο controller, π.χ. στο
   `/enrollments/delete`. Πού κάνει redirect μετά;
9. **(Μετά το βήμα 13) Διαγραφή μαθήματος.** Προσθέστε κουμπί «Διαγραφή» στη σελίδα του μαθήματος. Αν το μάθημα έχει
   εγγραφές, η βάση αρνείται (13.2) και η εφαρμογή βγάζει σελίδα 500. Κάντε τη διαγραφή να δείχνει αντί γι' αυτό το
   μήνυμα «Το μάθημα έχει εγγραφές και δεν μπορεί να διαγραφεί.», με δύο τρόπους: (α) με έναν έλεγχο πριν από το
   `DELETE`, (β) πιάνοντας το `SQLIntegrityConstraintViolationException`, όπως στην άσκηση 3. Ποιος από τους δύο
   είναι ασφαλής αν κάποιος γράψει έναν φοιτητή στο μάθημα την ίδια στιγμή;
10. **(Μετά το βήμα 13) Μοναδικός τίτλος.** Δύο μαθήματα με τον ίδιο τίτλο μπερδεύουν τη λίστα της εγγραφής. Προσθέστε
    `ALTER TABLE courses ADD CONSTRAINT uq_courses_title UNIQUE (title);`, μια `findByTitle` στο `CourseRepository`,
    και το μήνυμα «Υπάρχει ήδη μάθημα με αυτόν τον τίτλο.» στη φόρμα νέου μαθήματος. Δοκιμάστε τίτλο που διαφέρει
    μόνο στα κεφαλαία: τι λέει η βάση (θυμηθείτε το `_ci` στο `utf8mb4_unicode_ci` της ενότητας 3) και τι η Java;
