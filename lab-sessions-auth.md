# Lab: Sessions και authentication

Οδηγός εργαστηρίου, βήμα‑βήμα. Μέχρι τώρα η εφαρμογή μας δεν ξέρει **ποιος** τη χρησιμοποιεί: όποιος ανοίξει το URL
μπορεί να δει, να προσθέσει, να αλλάξει και να σβήσει φοιτητές. Εδώ προσθέτουμε **χρήστες**, **login** και
**logout**, και κλειδώνουμε τις σελίδες που δεν πρέπει να είναι ανοιχτές σε όλους.

> **Κώδικας εκκίνησης:** **[studentlab-courses.zip](studentlab-courses.zip)**. Είναι το project όπως είναι στο
> **τέλος της ενότητας 13** του [lab-db.md](lab-db.md): φοιτητές, μαθήματα και εγγραφές στη MySQL, κοινό μενού με
> `header.jspf`.
>
> 1. Αποσυμπιέστε το zip σε έναν φάκελο της επιλογής σας.
> 2. Στο NetBeans: **File → Open Project…** → επιλέξτε τον φάκελο `studentlab` → **Open Project**.
> 3. Αν δεν έχετε ήδη τη βάση από το lab-db, τρέξτε το script της [βάσης εκκίνησης](#η-βάση-εκκίνησης) παρακάτω.
> 4. Δεξί κλικ στο project → **Run**, και ελέγξτε ότι ανοίγει η λίστα φοιτητών
>    (<http://localhost:8080/studentlab/students>) πριν προχωρήσετε.
>
> Αν έχετε κάνει και την [ενότητα 14](lab-db.md#14-επέκταση-connection-pool-με-datasource) του lab-db (connection
> pool), μπορείτε να συνεχίσετε από το δικό σας project: ο κώδικας αυτού του lab καλεί μόνο το
> `DatabaseConnection.getConnection()`, που δουλεύει ίδια με ή χωρίς pool.

Για να γίνει αυτό, η εφαρμογή πρέπει να **θυμάται** ότι ένας browser έκανε login πριν από λίγο. Το HTTP μόνο του δεν
θυμάται τίποτα. Γι' αυτό ξεκινάμε από τις βασικές έννοιες: **cookies**, **sessions**, **scopes**, και τη διαφορά
**authentication** και **authorization**. Μετά τις χρησιμοποιούμε στον κώδικα.

Στο τέλος του lab:

- οι χρήστες είναι αποθηκευμένοι στη βάση, με τον κωδικό τους **κρυπτογραφικά κατακερματισμένο** (hash), όχι
  σε απλό κείμενο,
- ο χρήστης κάνει login μία φορά, και η εφαρμογή τον «θυμάται» σε όλες τις σελίδες μέχρι να κάνει logout ή να λήξει
  το session,
- **ένα** φίλτρο (`Filter`) ελέγχει σε κάθε request αν ο χρήστης έχει δικαίωμα να δει τη σελίδα, αντί να
  επαναλαμβάνεται ο ίδιος έλεγχος σε κάθε controller,
- το μενού δείχνει ποιος είναι συνδεδεμένος και ένα κουμπί «Αποσύνδεση»,
- (επέκταση) κάποιες ενέργειες, όπως η διαγραφή φοιτητή, επιτρέπονται μόνο σε **διαχειριστές**.

## Η βάση εκκίνησης

Αν η MySQL σας είναι **άδεια** (νέος υπολογιστής, νέο container), το παρακάτω script φτιάχνει ό,τι έφτιαξαν οι
ενότητες [3](lab-db.md#3-δημιουργία-βάσης-και-χρήστη), [4](lab-db.md#4-ο-πίνακας-students) και
[13.2](lab-db.md#132-από-το-class-diagram-στους-πίνακες) του lab-db: τη βάση `studentlab`, τον χρήστη
`studentlab` / `studentlab123`, και τους πίνακες `students`, `courses`, `enrollments` με λίγα δεδομένα. Αν έχετε
ήδη τη βάση από το lab-db, **δεν** χρειάζεται. Αν το τρέξετε κατά λάθος, δεν πειράζει: δεν σβήνει και δεν
διπλασιάζει τίποτα.

Κατεβάστε το **[studentlab-start.sql](studentlab-start.sql)** και τρέξτε το ως `root`:

```bash
mysql -u root -p < studentlab-start.sql
# ή, με Docker:
docker exec -i studentlab-mysql mysql -u root -proot < studentlab-start.sql
```

Ή αντιγράψτε το στην προτροπή `mysql>` (ή στο MySQL Workbench). Στο τέλος πρέπει να δείτε 2 φοιτητές, 4 μαθήματα
και 3 εγγραφές.

> **Docker:** όπως στο lab-db, ο χρήστης πρέπει να είναι `'studentlab'@'%'` αντί για `'studentlab'@'localhost'`.
> Αλλάξτε το στις δύο γραμμές `CREATE USER` και `GRANT` πριν το τρέξετε.

```sql
-- ============================================================================
-- studentlab: η βάση όπως είναι στο τέλος της ενότητας 13 του lab-db
-- (φοιτητές, μαθήματα, εγγραφές). Σημείο εκκίνησης για το lab-sessions-auth.
--
-- Τρέξτε το ως root:
--   mysql -u root -p < studentlab-start.sql
--   docker exec -i studentlab-mysql mysql -u root -proot < studentlab-start.sql
--
-- Μπορεί να τρέξει και δεύτερη φορά: δεν σβήνει και δεν διπλασιάζει δεδομένα.
-- ============================================================================

-- Τα ελληνικά του script φτάνουν σωστά στη MySQL ακόμα κι αν το τερματικό δεν είναι UTF-8
SET NAMES utf8mb4;

-- 1. Η βάση
CREATE DATABASE IF NOT EXISTS studentlab
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

-- 2. Ο χρήστης της εφαρμογής, με δικαιώματα μόνο στη βάση studentlab.
--    Docker: αλλάξτε το 'localhost' σε '%' και στις δύο γραμμές (lab-db, ενότητα 3).
CREATE USER IF NOT EXISTS 'studentlab'@'localhost' IDENTIFIED BY 'studentlab123';
GRANT ALL PRIVILEGES ON studentlab.* TO 'studentlab'@'localhost';
FLUSH PRIVILEGES;

USE studentlab;

-- 3. Φοιτητές (lab-db, ενότητα 4)
CREATE TABLE IF NOT EXISTS students (
    am      INT          PRIMARY KEY,
    name    VARCHAR(100) NOT NULL,
    surname VARCHAR(100) NOT NULL,
    email   VARCHAR(255) NOT NULL
);

-- 4. Μαθήματα και εγγραφές (lab-db, ενότητα 13.2)
CREATE TABLE IF NOT EXISTS courses (
    id    INT          PRIMARY KEY AUTO_INCREMENT,
    title VARCHAR(200) NOT NULL,
    ects  INT          NOT NULL,
    CHECK (ects BETWEEN 1 AND 30)
);

CREATE TABLE IF NOT EXISTS enrollments (
    student_am INT NOT NULL,
    course_id  INT NOT NULL,
    grade      INT NULL,                -- NULL: γραμμένος, χωρίς βαθμό ακόμα

    PRIMARY KEY (student_am, course_id),
    FOREIGN KEY (student_am) REFERENCES students (am) ON DELETE CASCADE,
    FOREIGN KEY (course_id)  REFERENCES courses (id),
    CHECK (grade BETWEEN 0 AND 10)
);

-- 5. Αρχικά δεδομένα. INSERT IGNORE: αν υπάρχουν ήδη, απλώς προσπερνιούνται.
INSERT IGNORE INTO students (am, name, surname, email) VALUES
    (21390001, 'Γιώργος', 'Παπαδόπουλος', 'gpap@uniwa.gr'),
    (21390002, 'Μαρία',   'Νικολάου',     'mnik@uniwa.gr');

INSERT IGNORE INTO courses (id, title, ects) VALUES
    (1, 'Προγραμματισμός Διαδικτύου', 6),
    (2, 'Βάσεις Δεδομένων', 6),
    (3, 'Αντικειμενοστρεφής Προγραμματισμός', 5),
    (4, 'Δίκτυα Υπολογιστών', 5);

INSERT IGNORE INTO enrollments (student_am, course_id, grade) VALUES
    (21390001, 1, 8),
    (21390001, 2, NULL),
    (21390002, 1, 6);

SELECT COUNT(*) AS students FROM students;
SELECT COUNT(*) AS courses FROM courses;
SELECT COUNT(*) AS enrollments FROM enrollments;
```

Ο πίνακας `users` **δεν** είναι στο script: τον φτιάχνουμε στην [ενότητα 11](#11-ο-πίνακας-users).

## Περιεχόμενα

- [1. Το HTTP δεν θυμάται](#1-το-http-δεν-θυμάται)
- [2. Cookies](#2-cookies)
- [3. Το session (HttpSession)](#3-το-session-httpsession)
- [4. Request, session, application: πόσο ζει ένα attribute](#4-request-session-application-πόσο-ζει-ένα-attribute)
- [5. Ρυθμίσεις του session στο web.xml](#5-ρυθμίσεις-του-session-στο-webxml)
- [6. Authentication και authorization](#6-authentication-και-authorization)
- [7. Τι μπορεί να πάει στραβά: ασφάλεια](#7-τι-μπορεί-να-πάει-στραβά-ασφάλεια)
- [8. Η εικόνα συνολικά](#8-η-εικόνα-συνολικά)
- [9. Τι θα φτιάξουμε](#9-τι-θα-φτιάξουμε)
- [10. Πρώτα βήματα: web.xml και index.html](#10-πρώτα-βήματα-webxml-και-indexhtml)
- [11. Ο πίνακας users](#11-ο-πίνακας-users)
- [12. Η κλάση User](#12-η-κλάση-user)
- [13. Hash κωδικών: η PasswordHasher](#13-hash-κωδικών-η-passwordhasher)
- [14. Το UserRepository](#14-το-userrepository)
- [15. Εγγραφή χρήστη](#15-εγγραφή-χρήστη)
- [16. Login](#16-login)
- [17. Logout και το μενού](#17-logout-και-το-μενού)
- [18. Το AuthenticationFilter](#18-το-authenticationfilter)
- [19. Εκτέλεση και δοκιμή](#19-εκτέλεση-και-δοκιμή)
- [20. Επέκταση: ρόλοι και 403](#20-επέκταση-ρόλοι-και-403)
- [21. Επέκταση: μία σελίδα λάθους](#21-επέκταση-μία-σελίδα-λάθους)
- [22. Επέκταση: παρακολούθηση του session](#22-επέκταση-παρακολούθηση-του-session)
- [Συχνά προβλήματα](#συχνά-προβλήματα)
- [Ασκήσεις](#ασκήσεις)

> **Παλιό υλικό στο internet.** Σε πολλά tutorials θα δείτε `import javax.servlet.*` και
> `<%@ taglib uri="http://java.sun.com/jsp/jstl/core" %>`. Αυτά είναι για Tomcat 9 και παλαιότερους. Από τον
> Tomcat 10 και μετά (εμείς: 10.1 ή 11) το πακέτο λέγεται **`jakarta.servlet`** και το taglib **`jakarta.tags.core`**.
> Ο κώδικας είναι κατά τα άλλα ίδιος: αλλάζετε μόνο τα `import` και το `uri`.

---

## 1. Το HTTP δεν θυμάται

Το HTTP είναι **stateless** (χωρίς κατάσταση): κάθε request είναι **ανεξάρτητο** από τα προηγούμενα. Ο Tomcat
παίρνει ένα request, στέλνει μια απάντηση, και «ξεχνά». Όταν έρθει το επόμενο request από τον ίδιο browser, δεν έχει
κανέναν τρόπο να ξέρει ότι είναι ο ίδιος browser.

```mermaid
sequenceDiagram
    participant B as Browser
    participant T as Tomcat
    B->>T: POST /studentlab/login (username=maria, password=...)
    T-->>B: «Σωστός κωδικός, καλώς ήρθες»
    Note over T: ...και το ξεχνά
    B->>T: GET /studentlab/students/new
    T-->>B: «Ποιος είσαι#59; Δεν σε ξέρω.»
```

Για στατικές σελίδες αυτό είναι πλεονέκτημα: ο server δεν κρατά τίποτα στη μνήμη για κάθε επισκέπτη, οπότε
εξυπηρετεί εύκολα χιλιάδες. Για μια εφαρμογή με login όμως, χρειαζόμαστε **κατάσταση** (*state*): «αυτός ο browser
έχει κάνει login ως `maria`».

Υπάρχουν τέσσερις τρόποι να κρατηθεί κάποια κατάσταση ανάμεσα σε requests:

| Τρόπος | Πώς δουλεύει | Μειονέκτημα |
|--------|--------------|-------------|
| **Κρυφά πεδία φόρμας** | `<input type="hidden" name="user" value="maria">` σε κάθε φόρμα | Δουλεύει μόνο από φόρμα σε φόρμα. Ο χρήστης αλλάζει την τιμή με F12. |
| **Παράμετροι στο URL** | `/students?user=maria` σε κάθε link | Πρέπει να μπει σε **κάθε** link. Φαίνεται, αντιγράφεται, μένει στο ιστορικό. |
| **Cookies** | Ο browser κρατά μια τιμή και τη στέλνει μόνος του σε κάθε request | Ο χρήστης μπορεί να τη διαβάσει **και να την αλλάξει**. |
| **Session στον server** | Ο server κρατά τα δεδομένα· ο browser κρατά μόνο ένα τυχαίο **αναγνωριστικό** σε cookie | Ο server ξοδεύει μνήμη για κάθε χρήστη. |

Οι πραγματικές εφαρμογές συνδυάζουν τα δύο τελευταία: ένα **cookie** που περιέχει **μόνο** ένα αναγνωριστικό, και
ένα **session** στον server που περιέχει τα δεδομένα. Αυτό είναι το `HttpSession` της Java, και αυτό θα
χρησιμοποιήσουμε.

---

## 2. Cookies

Ένα **cookie** είναι ένα ζευγάρι **όνομα=τιμή** (κείμενο, λίγα KB) που ο server ζητά από τον browser να κρατήσει. Ο
browser το στέλνει μετά **αυτόματα** σε κάθε request προς τον ίδιο server. Όλα γίνονται με δύο HTTP headers:

**1. Ο server στέλνει το cookie**, με τον header `Set-Cookie` στην απάντηση:

```http
HTTP/1.1 200 OK
Content-Type: text/html;charset=UTF-8
Set-Cookie: theme=dark; Max-Age=2592000; Path=/studentlab
```

**2. Ο browser το επιστρέφει** σε κάθε επόμενο request, με τον header `Cookie`:

```http
GET /studentlab/students HTTP/1.1
Host: localhost:8080
Cookie: theme=dark
```

Ο server δεν «διαβάζει» τίποτα από τον υπολογιστή του χρήστη: απλώς ο browser του στέλνει πίσω ό,τι του είχε δώσει.

### 2.1 Οι ιδιότητες (attributes) ενός cookie

Μετά το `όνομα=τιμή`, το `Set-Cookie` έχει ιδιότητες που λένε στον browser **πότε** και **πού** να στέλνει το cookie:

| Ιδιότητα | Τι κάνει | Παράδειγμα |
|----------|----------|------------|
| `Path` | Το cookie στέλνεται μόνο σε URLs που ξεκινούν από αυτό το path. | `Path=/studentlab`: όχι σε άλλες εφαρμογές του ίδιου Tomcat |
| `Domain` | Σε ποιο domain (και subdomains) στέλνεται. Αν λείπει, μόνο στο domain που το έστειλε. | `Domain=uniwa.gr` |
| `Max-Age` / `Expires` | Πότε λήγει. **Αν λείπει**, το cookie σβήνει όταν κλείσει ο browser (*session cookie*). `Max-Age=0` το σβήνει αμέσως. | `Max-Age=2592000` (30 μέρες) |
| `HttpOnly` | Η JavaScript της σελίδας **δεν** μπορεί να το διαβάσει (`document.cookie`). Στέλνεται μόνο με τα requests. | προστασία από XSS (ενότητα 7) |
| `Secure` | Στέλνεται **μόνο** μέσω HTTPS, ποτέ σε απλό HTTP. | προστασία από υποκλοπή στο δίκτυο |
| `SameSite` | Αν στέλνεται όταν το request ξεκινά από **άλλο** site (π.χ. μια φόρμα σε κακόβουλη σελίδα που κάνει POST στη δική μας). `Strict` (αυστηρό: ποτέ), `Lax` (χαλαρό: μόνο σε link/GET) ή `None` (χωρίς περιορισμό). Περισσότερα στην [7.3](#73-csrf-και-samesite-λίγο-πιο-αναλυτικά). | προστασία από CSRF (ενότητα 7) |

### 2.2 Cookies στη Java

```java
// Δημιουργία: προστίθεται ένας header Set-Cookie στην απάντηση
Cookie theme = new Cookie("theme", "dark");
theme.setMaxAge(30 * 24 * 60 * 60);          // δευτερόλεπτα: 30 μέρες
theme.setPath(request.getContextPath());     // "/studentlab"
theme.setHttpOnly(true);
response.addCookie(theme);

// Ανάγνωση: ό,τι έστειλε ο browser στον header Cookie
Cookie[] cookies = request.getCookies();     // null αν δεν έστειλε κανένα!
if (cookies != null) {
    for (Cookie c : cookies) {
        if (c.getName().equals("theme")) {
            String value = c.getValue();
        }
    }
}
```

Στη JSP, το EL έχει έτοιμο το implicit object `cookie`: `${cookie.theme.value}`.

> **Ένα cookie δεν είναι ασφαλές μέρος για αποφάσεις.** Ο χρήστης βλέπει και **αλλάζει** τα cookies του με δύο
> κλικ (F12). Αν η εφαρμογή έκανε `Set-Cookie: role=admin` και μετά πίστευε ό,τι λέει το cookie, οποιοσδήποτε θα
> γινόταν admin γράφοντας `role=admin`. Σε cookie βάζουμε μόνο πράγματα που δεν πειράζει να τα αλλάξει ο χρήστης
> (π.χ. προτίμηση χρωμάτων), ή ένα **τυχαίο αναγνωριστικό** που δεν μαντεύεται. Αυτό ακριβώς κάνει το session.

### 2.3 Δείτε τα στον browser

Στα Developer Tools (F12):

- **Chrome / Edge:** καρτέλα **Application** → **Storage → Cookies** → `http://localhost:8080`.
- **Firefox:** καρτέλα **Storage** → **Cookies**.

Εκεί φαίνεται κάθε cookie με τις ιδιότητές του (στήλες `Path`, `Expires`, `HttpOnly`, `Secure`, `SameSite`). Στην
καρτέλα **Network**, αν κάνετε κλικ σε ένα request, βλέπετε τους headers `Cookie` και `Set-Cookie`. Θα τα
χρησιμοποιούμε συχνά σε αυτό το lab.

### 2.4 Πότε χρησιμοποιούμε cookies και πότε όχι

Δύο ιδιότητες καθορίζουν τι μπαίνει σε ένα cookie:

1. Ο χρήστης το **βλέπει και το αλλάζει**, όπως είδαμε στην 2.2.
2. Ο browser το στέλνει **σε κάθε request που ταιριάζει** στο domain και στο `Path` του, ακόμα και για μια εικόνα ή
   ένα αρχείο CSS.

| Χρήση | Cookie; | Γιατί |
|---|---|---|
| Αναγνωριστικό session (`JSESSIONID`) | **Ναι** | Είναι η κύρια χρήση. Το cookie κρατά μόνο ένα τυχαίο id και όλα τα δεδομένα μένουν στον server (ενότητα 3). |
| Προτιμήσεις: γλώσσα, θέμα (dark/light), «έκλεισα το banner» | **Ναι** | Αν ο χρήστης τις αλλάξει, το μόνο που πετυχαίνει είναι να αλλάξει τη δική του εμφάνιση. |
| «Να με θυμάσαι» (remember me) | **Ναι, με προσοχή** | Βάζουμε ένα τυχαίο token με μεγάλο `Max-Age`, που ο server κρατά **hashed** στη βάση, όπως τους κωδικούς. Ποτέ username ή κωδικό. |
| Κωδικοί, προσωπικά στοιχεία (ΑΜΚΑ, διεύθυνση, βαθμοί) | **Όχι** | Τα βλέπει όποιος έχει πρόσβαση στον browser, ταξιδεύουν σε κάθε request και μένουν στον δίσκο. Τα κρατάμε στη βάση ή στο session. |
| Ό,τι κρίνει μια απόφαση του server: `role=ADMIN`, `userId=5`, τιμή καλαθιού | **Όχι** | Ο χρήστης τα αλλάζει από τα DevTools. Ο ρόλος μπαίνει στο **session** (ενότητα 20). |
| Πολλά δεδομένα (καλάθι με 50 προϊόντα, ιστορικό) | **Όχι** | Το όριο είναι περίπου **4 KB** ανά cookie και οι servers δέχονται περιορισμένο μέγεθος headers (Tomcat: 8 KB, αλλιώς 400). Στο HTTP/1.1 το cookie ξαναστέλνεται ολόκληρο σε κάθε request. Στο HTTP/2 και HTTP/3 οι headers συμπιέζονται, οπότε το κόστος μειώνεται, αλλά τα όρια μένουν. Τα βάζουμε στο session ή στη βάση. |
| Δεδομένα που χρειάζεται μόνο η JavaScript της σελίδας | **Όχι** | Για αυτά υπάρχουν τα `localStorage` και `sessionStorage`, που δεν στέλνονται στον server. Εκεί όμως **όχι** tokens: τα διαβάζει κάθε script της σελίδας, άρα και ένα script από XSS. |
| Κλήσεις σε API από άλλο πρόγραμμα (όχι browser) | **Όχι** | Το πρόγραμμα στέλνει το κλειδί του σε header (`Authorization` ή `X-API-Key`), όπως στο [lab-rest, ενότητα 32](lab-rest.md#32-επέκταση-api-key). Ο browser δεν προσθέτει headers μόνος του όπως κάνει με τα cookies, άρα δεν υπάρχει CSRF. |
| Tracking/διαφήμιση από τρίτα sites (third‑party cookies) | **Αποφεύγεται** | Οι browsers τα μπλοκάρουν όλο και περισσότερο, και το GDPR με την οδηγία ePrivacy απαιτούν **συγκατάθεση** του χρήστη. |

> **Συγκατάθεση (cookie banner).** Η νομοθεσία στην ΕΕ ζητά συγκατάθεση για cookies που **δεν είναι απολύτως
> απαραίτητα**: analytics, διαφήμιση, tracking. Το cookie του session και ένα cookie γλώσσας είναι απαραίτητα για
> τη λειτουργία της σελίδας, οπότε **δεν** χρειάζονται banner. Γι' αυτό η εφαρμογή του lab δεν χρειάζεται cookie
> banner.

Ο γενικός κανόνας: στο cookie μπαίνει **ένα κλειδί**, και τα δεδομένα μένουν στον server.

---

## 3. Το session (HttpSession)

Ένα **session** είναι ένας «χώρος αποθήκευσης» **στη μνήμη του Tomcat**, ένας για κάθε browser. Μέσα του η εφαρμογή
βάζει ό,τι θέλει να θυμάται για αυτόν τον browser, π.χ. ποιος χρήστης έκανε login. Κάθε session έχει ένα
**αναγνωριστικό** (session ID): ένα μεγάλο τυχαίο κείμενο, όπως `8F3A9C21E0B44D6F...`. Ο Tomcat στέλνει το ID στον
browser σε ένα cookie με όνομα **`JSESSIONID`**.

Ο browser δηλαδή κρατά μόνο το «κλειδί». Τα δεδομένα μένουν στον server, όπου ο χρήστης δεν μπορεί να τα αλλάξει.

| Πού | Τι υπάρχει |
|-----|------------|
| **Browser** | μόνο το cookie `JSESSIONID=8F3A9C21E0B44D6F...` |
| **Tomcat (μνήμη)** | ένας «πίνακας» ID → session, και σε κάθε session ένα `Map` με attributes, π.χ. `"user"` → ένα αντικείμενο `User` |

### 3.1 Πώς δένονται το cookie και το session

```mermaid
sequenceDiagram
    participant B as Browser
    participant T as Tomcat
    participant S as Sessions στη μνήμη του Tomcat
    B->>T: GET /studentlab/login (χωρίς cookie)
    T->>S: login.jsp → getSession() → δεν υπάρχει, φτιάξε νέο με ID 8F3A...
    T-->>B: 200 OK, η φόρμα login<br/>Set-Cookie: JSESSIONID=8F3A...#59; Path=/studentlab#59; HttpOnly
    Note over S: session 8F3A... (άδειο)
    B->>T: POST /studentlab/login<br/>Cookie: JSESSIONID=8F3A...
    T->>S: getSession() → βρες το session 8F3A...
    T->>S: changeSessionId() → το 8F3A... γίνεται C71E...
    T->>S: session.setAttribute("user", maria)
    T-->>B: 302 Redirect<br/>Set-Cookie: JSESSIONID=C71E...#59; Path=/studentlab#59; HttpOnly
    Note over S: session C71E... (user = maria)
    B->>T: GET /studentlab/students<br/>Cookie: JSESSIONID=C71E...
    T->>S: βρες το session C71E...
    S-->>T: attributes: user = maria
    T-->>B: 200 OK, «Συνδεδεμένη: maria»
```

1. **Πρώτη φορά (`GET /login`):** η σελίδα του login είναι JSP, και κάθε JSP καλεί από μόνη της
   `request.getSession()` (3.2). Ο Tomcat δεν βρίσκει cookie `JSESSIONID` στο request, οπότε δημιουργεί ένα νέο
   αντικείμενο `HttpSession` στη μνήμη του, του δίνει ένα τυχαίο ID, και προσθέτει στην απάντηση
   `Set-Cookie: JSESSIONID=...`. Το session υπάρχει, αλλά είναι **άδειο**: ο χρήστης δεν έχει κάνει ακόμα login.
2. **Το login (`POST /login`):** ο browser στέλνει μόνος του το cookie που πήρε. Ο Tomcat δεν φτιάχνει νέο session:
   βρίσκει το άδειο που υπάρχει ήδη, και ο κώδικάς μας του δίνει **νέο ID** (`changeSessionId()`) και βάζει μέσα το
   attribute `user`. Η απάντηση έχει νέο `Set-Cookie` με το νέο ID, και από εκεί και πέρα ο browser στέλνει αυτό.

   > **Γιατί νέο ID;** Το session ID είναι το μόνο που χρειάζεται κάποιος για να «γίνει» εμείς: όποιος στείλει
   > `JSESSIONID=8F3A...` παίρνει το session με το `user` μέσα. Το `8F3A...` όμως υπήρχε **πριν** το login, όταν το
   > session ήταν άδειο και ακίνδυνο, οπότε μπορεί να το ξέρει και κάποιος άλλος. Ένας επιτιθέμενος, π.χ., ανοίγει τη
   > σελίδα, παίρνει ένα ID και καταφέρνει να το βάλει στον browser του θύματος. Αν το ID **δεν** αλλάξει, μόλις το
   > θύμα κάνει login, το ID που ξέρει ο επιτιθέμενος γίνεται ξαφνικά «συνδεδεμένο», και ο επιτιθέμενος μπαίνει ως το
   > θύμα χωρίς να ξέρει τον κωδικό. Η επίθεση λέγεται **session fixation**. Με το `changeSessionId()` το παλιό ID
   > παύει να ισχύει τη στιγμή του login: τα attributes μένουν, αλλά το κλειδί που ξέρει ο επιτιθέμενος δεν ανοίγει
   > πια τίποτα. Αναλυτικά, με κόμικ και διάγραμμα, στην [ενότητα 7.1](#71-session-fixation-λίγο-πιο-αναλυτικά).

3. **Κάθε επόμενο request (`GET /students`):** ο browser στέλνει το cookie με το νέο ID. Ο Tomcat διαβάζει το ID,
   βρίσκει το session με αυτό το ID στη μνήμη, και το «κολλάει» στο request. Ο κώδικάς μας το παίρνει πάλι με
   `request.getSession()`, και το attribute `user` είναι εκεί.

Το session είναι λοιπόν δύο πράγματα μαζί: ένα **cookie** (για να ξέρει ο Tomcat **ποιος** browser είναι) και ένα
**Map στον server** (για να ξέρει **τι** θυμάται για αυτόν).

> Το session ανήκει στον **browser**, όχι στον άνθρωπο. Αν ανοίξετε την εφαρμογή σε Chrome και σε Firefox, έχετε
> **δύο** sessions, άρα μπορείτε να είστε συνδεδεμένοι ως δύο διαφορετικοί χρήστες. Το ίδιο με ένα παράθυρο
> «ανώνυμης περιήγησης» (incognito). Είναι ο πιο εύκολος τρόπος να δοκιμάζετε την εφαρμογή με δύο χρήστες.

### 3.2 `getSession()` και `getSession(false)`

| Κλήση | Αν υπάρχει session | Αν **δεν** υπάρχει session |
|-------|--------------------|----------------------------|
| `request.getSession()` (ίδιο με `getSession(true)`) | το επιστρέφει | **δημιουργεί** νέο και το επιστρέφει. Δεν επιστρέφει ποτέ `null`. |
| `request.getSession(false)` | το επιστρέφει | επιστρέφει **`null`**, χωρίς να δημιουργήσει τίποτα |

Ο κανόνας:

- Όταν θέλουμε να **γράψουμε** στο session (login): `getSession()`.
- Όταν θέλουμε μόνο να **ελέγξουμε** αν υπάρχει κάτι (φίλτρο, logout): `getSession(false)`. Αλλιώς θα
  δημιουργούσαμε ένα άδειο session (και ένα cookie) για κάθε επισκέπτη που απλώς πέρασε από τη σελίδα.

> Μια JSP δημιουργεί session **μόνη της** μόλις ανοίξει, γιατί έχει από προεπιλογή `<%@ page session="true" %>`.
> Γι' αυτό συχνά θα δείτε cookie `JSESSIONID` στον browser πριν καν κάνετε login. Δεν πειράζει: το session
> υπάρχει, αλλά είναι **άδειο**. Αυτό που μετράει για το login είναι αν έχει μέσα το attribute `user`.

### 3.3 Οι μέθοδοι του `HttpSession`

| Μέθοδος | Τι κάνει |
|---------|----------|
| `setAttribute(String name, Object value)` | αποθηκεύει ένα αντικείμενο (αν υπάρχει ήδη με αυτό το όνομα, το αντικαθιστά) |
| `getAttribute(String name)` | επιστρέφει το αντικείμενο (ως `Object`, θέλει cast), ή `null` |
| `removeAttribute(String name)` | σβήνει ένα attribute |
| `getAttributeNames()` | `Enumeration` με τα ονόματα όλων των attributes |
| `invalidate()` | **καταστρέφει** το session: σβήνει όλα τα attributes και το ID παύει να ισχύει |
| `getId()` | το session ID (η τιμή του `JSESSIONID`) |
| `isNew()` | `true` αν ο browser δεν έχει στείλει ακόμα πίσω το cookie (δηλαδή μόλις φτιάχτηκε) |
| `getCreationTime()`, `getLastAccessedTime()` | πότε φτιάχτηκε, πότε ήρθε το τελευταίο request (ms από το 1970) |
| `setMaxInactiveInterval(int seconds)`, `getMaxInactiveInterval()` | μετά από πόσα **δευτερόλεπτα** αδράνειας λήγει |

Και μία στο `HttpServletRequest`:

| Μέθοδος | Τι κάνει |
|---------|----------|
| `request.changeSessionId()` | δίνει **νέο ID** στο υπάρχον session, κρατώντας τα attributes. Το χρειαζόμαστε στο login (ενότητα 7). |

### 3.4 Πότε τελειώνει ένα session

Ένα session δεν ζει για πάντα. Τελειώνει όταν:

1. **Ο κώδικας καλεί `session.invalidate()`**: αυτό κάνουμε στο logout.
2. **Λήγει από αδράνεια (timeout):** αν δεν έρθει κανένα request με αυτό το ID για κάποιο διάστημα (στον Tomcat
   από προεπιλογή **30 λεπτά**), ο Tomcat το σβήνει. Κάθε request «μηδενίζει» το χρονόμετρο, δηλαδή μετράει η
   **αδράνεια**, όχι ο συνολικός χρόνος.
3. **Ο browser χάνει το cookie:** το `JSESSIONID` δεν έχει `Max-Age`, οπότε σβήνει όταν κλείσει ο browser. Το
   session στον server ζει ακόμα, αλλά κανείς δεν έχει πια το κλειδί του· θα λήξει με timeout.
4. **Σταματά ή ξαναφορτώνεται η εφαρμογή:** τα sessions ζουν **μόνο στη μνήμη** του Tomcat. Χάνονται όλα όταν
   σταματά ο Tomcat, όταν γίνεται undeploy ή redeploy, και όταν γίνεται **reload** της εφαρμογής. Το NetBeans κάνει
   reload μετά από κάθε αλλαγή σε κλάση Java, οπότε μετά από ένα τέτοιο **Run** θα πρέπει να ξανακάνετε login. Μια
   αλλαγή μόνο σε JSP δεν χρειάζεται reload (ο Tomcat ξαναμεταγλωττίζει τη JSP), και εκεί παραμένετε συνδεδεμένοι.

> **Μπορούν τα sessions να επιβιώσουν από ένα restart;** Ναι, αλλά όχι από προεπιλογή. Αν στο `context.xml` της
> εφαρμογής προσθέσουμε `<Manager pathname="SESSIONS.ser"/>`, ο Tomcat γράφει τα sessions σε ένα αρχείο
> (`work/Catalina/localhost/studentlab/SESSIONS.ser`) όταν σταματά ή κάνει reload, και τα ξαναφορτώνει όταν
> ξεκινά. Για να γραφτεί ένα attribute σε αρχείο πρέπει η κλάση του να είναι **`Serializable`**· όσα δεν είναι,
> απλώς παραλείπονται. Το ίδιο ισχύει και σε μεγάλες εφαρμογές, όπου τα sessions αποθηκεύονται σε βάση ή μοιράζονται
> ανάμεσα σε πολλούς servers. Γι' αυτό η κλάση `User` που θα βάλουμε στο session κάνει `implements Serializable`:
> στο lab δεν το χρειαζόμαστε, αλλά είναι ο κανόνας για ό,τι μπαίνει σε session.

---

## 4. Request, session, application: πόσο ζει ένα attribute

![Χρονοδιάγραμμα με τρεις ζώνες. Application (ServletContext): μία μπάρα από το deploy ως το undeploy, με τα ίδια attributes για όλους τους χρήστες. Session (HttpSession): ένα ανά browser. Το session της Μαρίας (Chrome, user = maria) ξεκινά στο πρώτο της request και τελειώνει με logout και invalidate(). Του Νίκου (Firefox, user = nikos) τελειώνει με timeout μετά από 30 λεπτά χωρίς request. Request (HttpServletRequest): πολλά σύντομα requests μέσα σε κάθε session. Μεγέθυνση ενός request: controller, forward, JSP, HTML, σε λίγα ms. Ό,τι μπήκε με request.setAttribute ζει μέχρι να φύγει η απάντηση](images/lab-auth-scopes-timeline.svg)

Έχουμε ήδη χρησιμοποιήσει το `request.setAttribute(...)` για να δώσει ο controller δεδομένα στη JSP. Στην ενότητα 3
είδαμε ότι και το session έχει `setAttribute(...)`. Δεν είναι σύμπτωση: η Java έχει **τρία** αντικείμενα που
κρατούν attributes, και όλα έχουν τις **ίδιες** μεθόδους:

```java
request.setAttribute("x", value);                       // HttpServletRequest
request.getSession().setAttribute("x", value);          // HttpSession
getServletContext().setAttribute("x", value);           // ServletContext: η εφαρμογή συνολικά
```

Κάθε ένα είναι σαν ένα `Map<String, Object>` (`setAttribute`, `getAttribute`, `removeAttribute`). Η διαφορά τους
είναι **μία**: πόσο ζει το αντικείμενο που κρατά το `Map`, άρα πόσο ζει και ό,τι βάλουμε μέσα του, και ποιος το
βλέπει.

Αυτή τη διαφορά λέμε **scope** (εμβέλεια). Το scope **δεν** είναι ένα ακόμα αντικείμενο δίπλα στα τρία.
Είναι η **απάντηση στην ερώτηση** «σε **ποιο** από τα τρία αντικείμενα έβαλα το attribute;». «Το `user` είναι στο
session scope» σημαίνει απλώς «έγινε `session.setAttribute("user", ...)`». Οι μέθοδοι είναι ίδιες· αλλάζει μόνο
πού το βάζουμε:

| Scope (σε ποιο αντικείμενο) | Πόσο ζει | Ποιος το βλέπει | Java | EL |
|-------|----------|-----------------|------|----|
| **request** (`HttpServletRequest`) | ένα request (και ό,τι γίνει `forward` μέσα του) | μόνο αυτό το request | `request.setAttribute(...)` | `${requestScope.x}` |
| **session** (`HttpSession`) | μέχρι logout ή timeout ([3.4](#34-πότε-τελειώνει-ένα-session)) | όλα τα requests **του ίδιου browser** | `request.getSession().setAttribute(...)` | `${sessionScope.x}` |
| **application** (`ServletContext`) | όσο τρέχει η εφαρμογή | **όλοι** οι χρήστες | `getServletContext().setAttribute(...)` | `${applicationScope.x}` |

> Υπάρχει κι ένα τέταρτο, μικρότερο από όλα, το **page** scope: ζει μόνο όσο εκτελείται **μία** JSP (εκεί μπαίνει,
> π.χ., η μεταβλητή ενός `<c:forEach var="s">`). Από τον controller δεν το βλέπουμε ποτέ. Στο EL γράφεται
> `${pageScope.x}`.

> **Τα `requestScope`, `sessionScope`, `applicationScope` (και `pageScope`)** είναι **implicit objects** του EL:
> υπάρχουν σε κάθε JSP χωρίς δήλωση και χωρίς taglib. Το καθένα είναι ένα `Map` με τα attributes του αντίστοιχου
> scope, οπότε το `${sessionScope.user}` είναι το ίδιο με το `session.getAttribute("user")`. Αν το όνομα έχει τελεία
> ή παύλα, γράφουμε `${requestScope['my.attr']}`. Στην ίδια οικογένεια ανήκουν και άλλα που ήδη χρησιμοποιούμε:
> `${param.am}` (παράμετροι του request), `${cookie.theme.value}` ([2.2](#22-cookies-στη-java)),
> `${header['User-Agent']}` (headers), `${initParam.x}` (`<context-param>` του web.xml) και
> `${pageContext.request.contextPath}` (τα ίδια τα αντικείμενα της σελίδας).

Αφού το scope είναι απλώς «σε ποιο Map», το **ίδιο** όνομα μπορεί να υπάρχει σε δύο scopes ταυτόχρονα, με
διαφορετικές τιμές. Όταν μια JSP γράφει σκέτο `${user}`, χωρίς να πει scope, το EL ψάχνει από το μικρότερο στο
μεγαλύτερο: page → **request** → **session** → application, και κρατά το **πρώτο** που βρει. Άρα, αν ο controller
του login βάλει τον χρήστη στο session, το `${user.username}` δουλεύει σε **κάθε** JSP, χωρίς ο κάθε controller να
κάνει `request.setAttribute("user", ...)`. Αυτό θα εκμεταλλευτούμε στο `header.jspf`.

**Πού βάζω τι:**

- **request:** ό,τι χρειάζεται μόνο για τη σελίδα που φτιάχνεται τώρα: η λίστα φοιτητών, ένα μήνυμα λάθους της
  φόρμας. Είναι ο default· αν δεν υπάρχει λόγος, εκεί.
- **session:** ό,τι αφορά τον **συγκεκριμένο** χρήστη σε πολλά requests: ποιος έκανε login, ένα καλάθι αγορών.
  Κρατάμε το session **μικρό**: κάθε συνδεδεμένος χρήστης έχει το δικό του αντίγραφο στη μνήμη του server. Δεν
  βάζουμε εκεί, π.χ., όλη τη λίστα φοιτητών.
- **application:** ό,τι είναι **ίδιο για όλους**, π.χ. ρυθμίσεις ή μια λίστα που φορτώνεται μία φορά στην εκκίνηση.
  Προσοχή: το βλέπουν όλοι μαζί, από πολλά threads ταυτόχρονα. Αν κάτι εκεί **αλλάζει** (π.χ. ένας μετρητής
  επισκέψεων), χρειάζεται thread-safe τύπος, όπως `AtomicInteger`, αλλιώς δύο ταυτόχρονα requests χάνουν αυξήσεις.

> **Request attributes και redirect.** Ένα request attribute **χάνεται** με το `sendRedirect`: ο browser κάνει
> **νέο** request, που δεν έχει τίποτα από το προηγούμενο. Με το `forward` αντίθετα επιβιώνει, γιατί όλα γίνονται
> μέσα στο **ίδιο** request. Θα το δούμε στο login: μετά από επιτυχημένο login κάνουμε redirect, άρα ό,τι πρέπει να
> «περάσει» στην επόμενη σελίδα μπαίνει στο session. Το ίδιο ισχύει για ένα μήνυμα τύπου «Ο φοιτητής
> καταχωρήθηκε» μετά από redirect: μπαίνει στο session και σβήνεται μόλις εμφανιστεί (**flash message**, άσκηση 3).

---

## 5. Ρυθμίσεις του session στο web.xml

Το cookie `JSESSIONID` το φτιάχνει ο Tomcat, όχι ο κώδικάς μας. Πώς θα είναι (πόσο ζει, ποιες ιδιότητες του 2.1 έχει)
το ρυθμίζουμε στο `web.xml`, μέσα στο `<web-app>`:

```xml
<session-config>
    <!-- 1. Μετά από 30 λεπτά αδράνειας το session λήγει -->
    <session-timeout>30</session-timeout>

    <!-- 2. Οι ιδιότητες του cookie JSESSIONID -->
    <cookie-config>
        <http-only>true</http-only>
        <attribute>
            <attribute-name>SameSite</attribute-name>
            <attribute-value>Lax</attribute-value>
        </attribute>
    </cookie-config>

    <!-- 3. Το session ID ταξιδεύει μόνο σε cookie -->
    <tracking-mode>COOKIE</tracking-mode>
</session-config>
```

Τρεις ρυθμίσεις:

1. **`<session-timeout>`**: πόσα **λεπτά** αδράνειας μέχρι να λήξει το session (3.4). Το 30 είναι και η προεπιλογή.
   Προσοχή: εδώ λεπτά, ενώ η `setMaxInactiveInterval` (3.3) θέλει **δευτερόλεπτα**.
2. **`<cookie-config>`**: οι ιδιότητες που θα έχει το `JSESSIONID` (ενότητα 2.1). Στον browser θα φαίνεται έτσι:

   ```http
   Set-Cookie: JSESSIONID=8F3A...; Path=/studentlab; HttpOnly; SameSite=Lax
   ```

   - **`HttpOnly`**: η JavaScript δεν μπορεί να διαβάσει το cookie.
   - **`SameSite=Lax`**: το cookie **δεν** στέλνεται όταν μια φόρμα σε **άλλο** site κάνει POST στη δική μας
     εφαρμογή. Στα κανονικά links στέλνεται κανονικά.

   Και τα δύο είναι άμυνες σε επιθέσεις που θα δούμε στην ενότητα 7.
3. **`<tracking-mode>COOKIE`**: το session ID πηγαίνει **μόνο** σε cookie. Χωρίς αυτό, ο Tomcat μπορεί να το βάλει
   μέσα στο URL (`/students;jsessionid=8F3A...`), όπου φαίνεται και μένει στο ιστορικό.

> **Και το `Secure`;** Θα το βάζαμε με `<secure>true</secure>`, ώστε το cookie να στέλνεται μόνο με HTTPS. Εμείς
> τρέχουμε σε `http://localhost`, οπότε ο browser δεν θα το έστελνε ποτέ, και το login δεν θα δούλευε. Σε μια
> πραγματική εφαρμογή (πάντα HTTPS) το βάζουμε οπωσδήποτε.

> Ο Tomcat διαβάζει το `web.xml` μόνο όταν ξεκινά η εφαρμογή: μετά από αλλαγή, **Clean and Build** και **Run**.

---

## 6. Authentication και authorization

Δύο λέξεις που μοιάζουν και συχνά μπερδεύονται:

| | **Authentication** (ταυτοποίηση) | **Authorization** (εξουσιοδότηση) |
|---|---|---|
| Ερώτηση | **Ποιος** είσαι; | Τι **επιτρέπεται** να κάνεις; |
| Πώς απαντιέται | username + κωδικός, έλεγχος στη βάση | κανόνες: «μόνο οι συνδεδεμένοι», «μόνο ο admin» |
| Πότε | μία φορά, στο login | σε **κάθε** request |
| Αν αποτύχει | **401 Unauthorized** (στην πράξη: «δεν σε ξέρω») | **403 Forbidden** («σε ξέρω, αλλά όχι») |
| Αναλογία | ο φύλακας ελέγχει την ταυτότητα στην είσοδο | η κάρτα σου ανοίγει μόνο κάποιες πόρτες |

Στην εφαρμογή μας:

- **Authentication** κάνει ο controller του login: παίρνει username και κωδικό, τα ελέγχει στη βάση, και αν είναι
  σωστά βάζει τον χρήστη στο session. Από εκεί και πέρα, «συνδεδεμένος» σημαίνει απλώς: *«το session έχει attribute
  `user`»*.
- **Authorization** κάνει ένα **φίλτρο**: πριν φτάσει κάθε request στον controller, κοιτάζει αν το session έχει
  `user`, και αν όχι, στέλνει τον browser στη σελίδα του login.

Γιατί φίλτρο και όχι ένας έλεγχος μέσα σε κάθε controller; Η εφαρμογή έχει ήδη οκτώ controllers, και θα προσθέσουμε κι άλλους. Αν ο
έλεγχος ήταν σε καθέναν, αρκεί να ξεχαστεί σε **έναν** για να μείνει μια σελίδα ανοιχτή. Το φίλτρο είναι ο
«πορτιέρης» που κάθεται μπροστά από όλους και ελέγχει σε **ένα** σημείο.

> Ο κωδικός **401** στο HTTP σημαίνει τυπικά «στείλε μου credentials με τον header `Authorization`». Ένας browser
> που παίρνει 401 δεν ξέρει να ανοίξει τη δική μας φόρμα login. Γι' αυτό, σε εφαρμογές με HTML σελίδες, όταν ο
> χρήστης δεν είναι συνδεδεμένος κάνουμε συνήθως **redirect στο login**, και κρατάμε το 401 για APIs που τα καλεί
> JavaScript. Το **403** το στέλνουμε όταν ο χρήστης **είναι** συνδεδεμένος αλλά δεν έχει δικαίωμα (π.χ. δεν είναι
> admin). Για τους κωδικούς θυμηθείτε το [lab-form](lab-form.md).

> **Δεν είναι ο μόνος τρόπος.** Ο Tomcat μπορεί να κάνει μόνος του authentication (*container‑managed
> security*: `<login-config>` και `<security-constraint>` στο `web.xml`, χρήστες σε ένα *Realm*), και σε μεγάλα
> projects χρησιμοποιούνται έτοιμα frameworks όπως το Spring Security. Εμείς το γράφουμε **με το χέρι**, για να
> φανεί τι ακριβώς γίνεται από κάτω· όλα αυτά τα εργαλεία κάνουν, στην ουσία, τα ίδια βήματα.

---

## 7. Τι μπορεί να πάει στραβά: ασφάλεια

Μετά το login, το cookie `JSESSIONID` **είναι** ο χρήστης: όποιος το έχει, ο server τον θεωρεί συνδεδεμένο, χωρίς
να ξαναζητήσει κωδικό. Γι' αυτό σχεδόν όλες οι επιθέσεις στρέφονται είτε στο να **κλέψουν** αυτό το cookie, είτε στο
να το **χρησιμοποιήσουν** χωρίς να το ξέρει ο χρήστης, είτε στους **κωδικούς**.

| Επίθεση | Τι κάνει ο επιτιθέμενος | Άμυνα |
|---------|-------------------------|-------|
| **Session hijacking μέσω XSS** | Περνά JavaScript στη σελίδα (π.χ. ως «όνομα φοιτητή»), που διαβάζει το `document.cookie` και του το στέλνει. | `HttpOnly` στο cookie, και `<c:out>` σε κάθε τιμή που γράφουμε στη σελίδα. |
| **Υποκλοπή στο δίκτυο** | Σε ανοιχτό Wi‑Fi διαβάζει τα requests, και μαζί το cookie (και τον κωδικό του login). | HTTPS παντού, και `Secure` στο cookie. |
| **Session fixation** | Βάζει το θύμα να χρησιμοποιήσει ένα session ID που **ξέρει ήδη** ο επιτιθέμενος. Το θύμα κάνει login, και το ID αυτό γίνεται «συνδεδεμένο». | Μετά από επιτυχημένο login: **`request.changeSessionId()`**. |
| **CSRF** (Cross‑Site Request Forgery) | Μια κακόβουλη σελίδα έχει μια κρυφή φόρμα που κάνει POST στο `/students/delete`. Ο browser του θύματος στέλνει μαζί και το cookie του, άρα το request περνά ως δικό του. | `SameSite=Lax` στο cookie, αλλαγές **μόνο** με POST (ποτέ με GET), και σε σοβαρές εφαρμογές ένα CSRF token σε κάθε φόρμα (7.3). |
| **Διαρροή της βάσης** | Κλέβει τον πίνακα `users` και διαβάζει τους κωδικούς. Οι περισσότεροι άνθρωποι χρησιμοποιούν τον ίδιο κωδικό και αλλού. | Ποτέ κωδικός σε απλό κείμενο: μόνο **hash με salt**, με αργό αλγόριθμο (7.2). |
| **User enumeration** | Δοκιμάζει usernames στο login και κοιτάζει το μήνυμα: «δεν υπάρχει χρήστης» ή «λάθος κωδικός». Έτσι μαθαίνει ποιοι λογαριασμοί υπάρχουν. | **Ίδιο** μήνυμα και στις δύο περιπτώσεις: «Λάθος username ή κωδικός». |

### 7.1 Session fixation, λίγο πιο αναλυτικά

Είναι η πιο «ύπουλη» από τις παραπάνω, γιατί ο κώδικας του login μοιάζει απόλυτα σωστός:

![Κόμικ σε 6 καρέ. 1: σε ένα κοινόχρηστο PC του εργαστηρίου ο επιτιθέμενος ανοίγει το login και σημειώνει το cookie JSESSIONID=AAA, ενώ το session είναι άδειο. 2: η Μαρία κάθεται στο ίδιο PC, όπου ο browser έχει ακόμα το AAA. 3: χωρίς changeSessionId, ο Tomcat γράφει user=maria στο session AAA. 4: ο επιτιθέμενος βάζει το AAA στον δικό του browser και μπαίνει ως maria χωρίς κωδικό. 5: με changeSessionId, το session κρατά τα attributes αλλά παίρνει νέο ID C71E και ο browser της Μαρίας νέο cookie. 6: το AAA δεν αντιστοιχεί πια σε κανένα session και ο επιτιθέμενος στέλνεται στο login](images/lab-auth-fixation-comic.svg)

Το ίδιο, πιο τυπικά:

```mermaid
sequenceDiagram
    participant A as Επιτιθέμενος
    participant V as Browser θύματος
    participant T as Tomcat
    A->>T: ανοίγει τη σελίδα, παίρνει JSESSIONID=AAA (άδειο session)
    A->>V: με κάποιον τρόπο βάζει στον browser του θύματος το JSESSIONID=AAA
    V->>T: POST /login (Cookie: JSESSIONID=AAA), σωστός κωδικός
    T->>T: session AAA: setAttribute("user", θύμα)
    A->>T: GET /students/new (Cookie: JSESSIONID=AAA)
    T-->>A: 200 OK: ο επιτιθέμενος είναι πλέον «το θύμα»
```

Το πρόβλημα είναι ότι το session ID **πριν** και **μετά** το login είναι το ίδιο. Η λύση είναι μία γραμμή: τη
στιγμή του login, το session παίρνει **νέο** ID, οπότε το `AAA` που ξέρει ο επιτιθέμενος δεν αντιστοιχεί πια σε
τίποτα.

```java
request.changeSessionId();     // ίδιο session, ίδια attributes, νέο ID
```

Ο Tomcat στέλνει ένα νέο `Set-Cookie: JSESSIONID=...` και ο browser του χρήστη συνεχίζει κανονικά.

### 7.2 Πώς αποθηκεύονται οι κωδικοί

Ο κωδικός **δεν** αποθηκεύεται ποτέ όπως είναι. Αποθηκεύουμε ένα **hash** του: το αποτέλεσμα μιας συνάρτησης που
πηγαίνει εύκολα από τον κωδικό στο hash, αλλά **όχι** ανάποδα. Στο login, κάνουμε hash τον κωδικό που έδωσε ο
χρήστης και συγκρίνουμε τα δύο hashes. Έτσι η εφαρμογή ελέγχει τον κωδικό **χωρίς να τον ξέρει**.

Δεν αρκεί όμως οποιοδήποτε hash:

1. **Salt.** Αν κάνουμε απλώς `SHA-256("123456")`, το αποτέλεσμα είναι **πάντα** το ίδιο. Δύο χρήστες με τον ίδιο
   κωδικό έχουν το ίδιο hash, και υπάρχουν έτοιμοι πίνακες με τα hashes εκατομμυρίων συνηθισμένων κωδικών. Γι' αυτό,
   **κάθε φορά που αποθηκεύουμε έναν κωδικό** (εγγραφή ή αλλαγή κωδικού) δημιουργούμε ένα **νέο** τυχαίο **salt** και
   κάνουμε hash το `salt + κωδικός`. Έτσι δύο χρήστες με τον ίδιο κωδικό έχουν διαφορετικά hashes, και ο ίδιος
   χρήστης παίρνει νέο salt ακόμα κι αν ξαναβάλει τον ίδιο κωδικό. Το salt δεν είναι μυστικό, απλώς κάνει κάθε hash
   μοναδικό (δείτε παρακάτω πού αποθηκεύεται).
2. **Αργός αλγόριθμος.** Το SHA‑256 φτιάχτηκε για να είναι **γρήγορο**: μια κάρτα γραφικών υπολογίζει δισεκατομμύρια
   το δευτερόλεπτο, άρα δοκιμάζει πολύ γρήγορα όλους τους πιθανούς κωδικούς. Για κωδικούς χρησιμοποιούμε αλγορίθμους
   που είναι **σκόπιμα αργοί** (επαναλαμβάνουν τον υπολογισμό χιλιάδες φορές): **PBKDF2**, **bcrypt**, **scrypt** ή
   **Argon2**. Για τον χρήστη που κάνει login, μερικά εκατοστά του δευτερολέπτου δεν φαίνονται. Για κάποιον που
   δοκιμάζει δισεκατομμύρια κωδικούς, η διαφορά είναι χρόνια.

**Πού αποθηκεύεται το salt;** Στη **βάση**, στην ίδια γραμμή με τον χρήστη, μαζί με το hash. Πρέπει να το
αποθηκεύσουμε: στο login θα ξανακάνουμε hash τον κωδικό που έδωσε ο χρήστης, και για να βγει το ίδιο αποτέλεσμα
χρειαζόμαστε το **ίδιο** salt που χρησιμοποιήθηκε στην εγγραφή.

Δεν χρειάζεται όμως ξεχωριστή στήλη. Το bcrypt, που θα χρησιμοποιήσουμε, βγάζει **ένα** String που περιέχει τα
πάντα, και αυτό το String μπαίνει στη στήλη `password_hash`:

```
 id | username | password_hash
----+----------+----------------------------------------------------------------
  1 | maria    | $2a$12$R9h/cIPz0gi.URNNX3kh2OPST9/PgBkqquzi.Ss7KIUgO2t0jWMUW
                 └──┬──┘└─────────┬──────────┘└──────────────┬──────────────┘
                    │             │                          │
               αλγόριθμος   salt (τυχαίο,                hash του
                και cost   διαφορετικό για            salt + κωδικός
                            κάθε χρήστη)
```

Στο login, η εφαρμογή διαβάζει αυτό το String, παίρνει από μέσα το salt και το cost, κάνει hash τον κωδικό που
έδωσε ο χρήστης με αυτά, και συγκρίνει με το τελευταίο κομμάτι.

**Μα αν κλαπεί η βάση, ο επιτιθέμενος έχει και το salt.** Ναι, και δεν πειράζει. Το salt δεν υπάρχει για να είναι
κρυφό, αλλά για να κάνει κάθε hash **μοναδικό**. Οι έτοιμοι πίνακες με hashes συνηθισμένων κωδικών είναι
φτιαγμένοι **χωρίς** salt, άρα είναι άχρηστοι. Και επειδή κάθε χρήστης έχει άλλο salt, ο επιτιθέμενος πρέπει να
δοκιμάσει τους πιθανούς κωδικούς για **κάθε χρήστη χωριστά**, με τον αργό αλγόριθμο. Τη δουλειά αυτή τη
δυσκολεύει ο αργός αλγόριθμος (σημείο 2), όχι η μυστικότητα του salt.

| Πώς αποθηκεύεται | Αν κλαπεί η βάση |
|------------------|------------------|
| `123456` (απλό κείμενο) | ο κωδικός φαίνεται αμέσως |
| `SHA2('123456', 256)` (hash χωρίς salt) | βρίσκεται σε δευτερόλεπτα από έτοιμους πίνακες |
| PBKDF2 / bcrypt με τυχαίο salt | κάθε κωδικός πρέπει να «σπάσει» χωριστά, πολύ αργά |

> Σε παλαιότερο υλικό θα δείτε `INSERT ... VALUES (..., SHA2(?, 256))` και
> `WHERE password = SHA2(?, 256)`, δηλαδή hash **μέσα στη MySQL**. Έχει δύο προβλήματα: είναι hash **χωρίς salt**
> και **γρήγορο** (η δεύτερη γραμμή του πίνακα), και ο κωδικός ταξιδεύει ως απλό κείμενο μέχρι τη βάση, όπου μπορεί
> να γραφτεί σε logs. Εμείς κάνουμε το hash **στη Java**, πριν μιλήσουμε με τη βάση.

### 7.3 CSRF και SameSite, λίγο πιο αναλυτικά

Ο browser στέλνει ένα cookie σε **κάθε** request προς το site του, όποια σελίδα κι αν το ξεκίνησε. Αν είστε
συνδεδεμένοι στο `studentlab` και ανοίξετε μια σελίδα στο `evil.com`, μια φόρμα εκεί μπορεί να κάνει POST στο
`http://localhost:8080/studentlab/students/delete`, και ο browser θα κολλήσει πάνω του το **δικό σας**
`JSESSIONID`. Για τον server, το request είναι δικό σας.

![Κόμικ σε 6 καρέ. 1: η Μαρία είναι συνδεδεμένη στο studentlab με cookie C71E. 2: σε άλλη καρτέλα ανοίγει το evil.com, που έχει ένα κουμπί «Κέρδισε iPad» το οποίο είναι κρυφή φόρμα POST στο /studentlab/students/delete με am=5. 3: χωρίς SameSite ο browser στέλνει μαζί το cookie C71E και ο Tomcat διαγράφει τον φοιτητή 5 ως maria. 4: ο φοιτητής χάθηκε, και ο επιτιθέμενος δεν χρειάστηκε ούτε κωδικό ούτε cookie. 5: με SameSite=Lax το POST από άλλο site φτάνει χωρίς cookie και ο Tomcat στέλνει τον ανώνυμο χρήστη στο login. 6: ένα link (GET) στέλνει το cookie, αλλά το /students/delete δέχεται μόνο POST και απαντά 405](images/lab-auth-csrf-comic.svg)

Η ιδιότητα `SameSite` του cookie (που βάλαμε στο `web.xml`, ενότητα 5) λέει στον browser πότε **να μη** στέλνει το
cookie, όταν το request ξεκινά από **άλλο** site:

| Τιμή | Request από άλλο site: στέλνεται το cookie; | Τι σημαίνει για τον χρήστη |
|------|---------------------------------------------|----------------------------|
| `Strict` | **Ποτέ** | Ασφαλέστατο, αλλά ενοχλητικό: αν πατήσετε ένα link προς την εφαρμογή από ένα email ή από το Google, φτάνετε **αποσυνδεδεμένοι**, γιατί το cookie δεν στάλθηκε. |
| `Lax` | **Μόνο** όταν ο χρήστης **πλοηγείται** στη σελίδα μας με **GET**: πατά ένα link ή γράφει το URL. **Όχι** σε POST, ούτε σε requests που κάνει «κρυφά» μια σελίδα (`<img>`, `<iframe>`, `fetch`). | Τα links από άλλα sites δουλεύουν κανονικά (είστε συνδεδεμένοι), αλλά μια φόρμα POST από το `evil.com` φτάνει **χωρίς** cookie, άρα ως ανώνυμος χρήστης, και το φίλτρο τη στέλνει στο login. |
| `None` | **Πάντα** (όπως παλιά) | Χρειάζεται για ειδικές περιπτώσεις (π.χ. η εφαρμογή μέσα σε `<iframe>` άλλου site). Απαιτεί και `Secure`. |

Το `Lax` είναι η λογική ισορροπία, με μία προϋπόθεση: **κάθε αλλαγή** (εγγραφή, διαγραφή, logout) γίνεται με
**POST**. Το `Lax` αφήνει να περάσουν τα GET από άλλα sites, οπότε αν η διαγραφή γινόταν με
`<a href="/students/delete?am=5">`, ένα link στο `evil.com` θα αρκούσε. Γι' αυτό σε αυτό το lab όλα τα κουμπιά που
αλλάζουν κάτι είναι φόρμες POST.

> **«Site» δεν σημαίνει ακριβώς «διεύθυνση».** Για το `SameSite`, δύο URLs είναι το ίδιο site αν έχουν το ίδιο
> σχήμα (`http`/`https`) και το ίδιο κύριο domain. Η **θύρα** δεν μετράει: το `localhost:8080` και το
> `localhost:3000` είναι το **ίδιο** site. Το `app.example.com` και το `www.example.com` επίσης.

> Οι νεότεροι browsers (Chrome, Edge) θεωρούν ήδη `Lax` ένα cookie χωρίς `SameSite`. Το γράφουμε όμως ρητά: δεν
> κάνουν όλοι οι browsers το ίδιο, και έτσι φαίνεται τι θέλουμε.

---

## 8. Η εικόνα συνολικά

Με όλα τα παραπάνω, να τι θα φτιάξουμε. Τρεις controllers και ένα φίλτρο:

| Κομμάτι | URL | Τι κάνει |
|---------|-----|----------|
| **Login controller** | `/login` | GET: δείχνει τη φόρμα. POST: ελέγχει τον κωδικό, `changeSessionId()`, βάζει τον χρήστη στο session, redirect. |
| **Logout controller** | `/logout` | POST: `invalidate()` στο session, redirect στο login. |
| **Register controller** | `/register` | GET: φόρμα. POST: hash του κωδικού και αποθήκευση νέου χρήστη. |
| **Authentication filter** | μπροστά από τις προστατευμένες σελίδες | Αν το session δεν έχει `user`: redirect στο login. Αλλιώς: `chain.doFilter(...)`, δηλαδή συνέχεια στον controller. |

```mermaid
sequenceDiagram
    participant B as Browser
    participant F as AuthenticationFilter
    participant L as LoginController
    participant C as Προστατευμένος controller
    participant S as Session
    B->>F: GET /students/new (χωρίς login)
    F->>S: getSession(false) → δεν έχει user
    F-->>B: 302 Redirect → /login
    B->>L: GET /login
    L-->>B: φόρμα login
    B->>L: POST /login (username, password)
    L->>L: έλεγχος στη βάση (hash)
    L->>S: changeSessionId(), setAttribute("user", ...)
    L-->>B: 302 Redirect → /students/new
    B->>F: GET /students/new (Cookie: JSESSIONID=νέο)
    F->>S: getSession(false) → έχει user
    F->>C: chain.doFilter(...)
    C-->>B: 200 OK, η φόρμα νέου φοιτητή
```

Παρατηρήστε ότι μετά το POST του login κάνουμε **redirect** και όχι forward (το μοτίβο
**Post/Redirect/Get**, όπως στη φόρμα καταχώρησης του [lab-form](lab-form.md)). Αν κάναμε forward σε μια σελίδα, ένα
refresh του browser θα ξανάστελνε τη φόρμα με τον κωδικό.

---

## 9. Τι θα φτιάξουμε

Νέα URLs:

| URL                       | Μέθοδος   | Controller              | Τι κάνει                                         |
|---------------------------|-----------|-------------------------|--------------------------------------------------|
| `/studentlab/register`    | GET, POST | `RegisterController`    | φόρμα εγγραφής / δημιουργία λογαριασμού          |
| `/studentlab/login`       | GET, POST | `LoginController`       | φόρμα σύνδεσης / έλεγχος κωδικού και login       |
| `/studentlab/logout`      | POST      | `LogoutController`      | τέλος του session                                |

Όλα τα **υπόλοιπα** URLs (φοιτητές, μαθήματα) θέλουν πλέον login. Χωρίς login ανοίγουν μόνο η αρχική σελίδα
(`index.html`), το `/login` και το `/register`.

Νέα και αλλαγμένα αρχεία:

```
studentlab/
├── pom.xml                                     + dependency jBCrypt
└── src/main/
    ├── java/gr/uniwa/ice/studentlab/
    │   ├── model/
    │   │   └── User.java                       ΝΕΟ   ο χρήστης (μπαίνει στο session)
    │   ├── security/
    │   │   └── PasswordHasher.java             ΝΕΟ   hash και έλεγχος κωδικών (bcrypt)
    │   ├── repository/
    │   │   └── UserRepository.java             ΝΕΟ   SQL για τον πίνακα users
    │   ├── filter/
    │   │   └── AuthenticationFilter.java       ΝΕΟ   ο «πορτιέρης»: χωρίς login → /login
    │   └── controller/
    │       ├── RegisterController.java         ΝΕΟ   /register
    │       ├── LoginController.java            ΝΕΟ   /login
    │       └── LogoutController.java           ΝΕΟ   /logout
    └── webapp/
        ├── index.html                          + link «Σύνδεση»
        └── WEB-INF/
            ├── web.xml                         + <session-config>
            └── views/
                ├── header.jspf                 ΑΛΛΑΖΕΙ: ποιος είναι συνδεδεμένος, κουμπί «Αποσύνδεση»
                ├── register.jsp                ΝΕΟ
                └── login.jsp                   ΝΕΟ
```

Οι controllers, τα repositories και οι JSP των φοιτητών και των μαθημάτων **δεν αλλάζουν**. Ο έλεγχος «είναι
συνδεδεμένος;» γίνεται **έξω** από αυτούς, στο φίλτρο. Αυτό είναι και το μεγάλο πλεονέκτημα του φίλτρου: μπορούμε να
κλειδώσουμε μια ολόκληρη εφαρμογή χωρίς να αγγίξουμε τον κώδικά της.

> **Από το παλιό υλικό:** στις παλιές σημειώσεις θα δείτε `UserDAO` και `LoginServlet`. Εμείς, όπως και στα
> προηγούμενα labs, λέμε **repository** και **controller**. Είναι ακριβώς τα ίδια πράγματα.

---

## 10. Πρώτα βήματα: web.xml και index.html

### 10.1 Οι ρυθμίσεις του session

Ανοίξτε το `web.xml` και προσθέστε μετά το `<welcome-file-list>` το `<session-config>` της
[ενότητας 5](#5-ρυθμίσεις-του-session-στο-webxml):

**Αρχείο:** `src/main/webapp/WEB-INF/web.xml`

```xml
  <welcome-file-list>
    <welcome-file>index.html</welcome-file>
  </welcome-file-list>

  <!-- Ρυθμίσεις του session (ενότητα 5) -->
  <session-config>
    <!-- 1. Μετά από 30 λεπτά αδράνειας το session λήγει -->
    <session-timeout>30</session-timeout>

    <!-- 2. Οι ιδιότητες του cookie JSESSIONID -->
    <cookie-config>
      <http-only>true</http-only>
      <attribute>
        <attribute-name>SameSite</attribute-name>
        <attribute-value>Lax</attribute-value>
      </attribute>
    </cookie-config>

    <!-- 3. Το session ID ταξιδεύει μόνο σε cookie -->
    <tracking-mode>COOKIE</tracking-mode>
  </session-config>
</web-app>
```

Κάντε **Run** και ανοίξτε τη λίστα φοιτητών με ανοιχτή την καρτέλα **Network** των Developer Tools. Στην απάντηση
του πρώτου request, αν δεν έχετε ήδη cookie, θα δείτε:

```http
Set-Cookie: JSESSIONID=AC45F33F6D560AE8F71EF49D66DD7D70; Path=/studentlab; HttpOnly; SameSite=Lax
```

Το session το δημιούργησε η JSP της λίστας (θυμηθείτε το `session="true"` του 3.2). Είναι ακόμα **άδειο**.

### 10.2 Η αρχική σελίδα

Το `index.html` είναι η σελίδα που ανοίγει στο `http://localhost:8080/studentlab/` (το `<welcome-file>` λίγο πιο
πάνω). Είναι **στατική** σελίδα, χωρίς το μενού του `header.jspf`, οπότε τα links για σύνδεση και εγγραφή τα
προσθέτουμε με το χέρι. Αλλάξτε την έτσι:

**Αρχείο:** `src/main/webapp/index.html`

```html
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>Student Lab</title>
</head>
<body>
    <h1>Student Lab</h1>
    <ul>
        <li><a href="students/new">Νέος φοιτητής</a></li>
        <li><a href="students">Λίστα φοιτητών</a></li>
        <li><a href="login">Σύνδεση</a> ή <a href="register">εγγραφή</a></li>
    </ul>
</body>
</html>
```

Η μόνη νέα γραμμή είναι η τελευταία `<li>`. Τα δύο links θα δώσουν **404** μέχρι να φτιάξουμε τους controllers
`/register` (ενότητα 15) και `/login` (ενότητα 16).

Όταν προσθέσουμε το φίλτρο (ενότητα 18), το `index.html` θα είναι μία από τις λίγες σελίδες που ανοίγουν **χωρίς**
login. Γι' αυτό εκεί πρέπει να υπάρχει τρόπος να φτάσει κανείς στη σύνδεση.

---

## 11. Ο πίνακας users

Συνδεθείτε ως `studentlab` στη βάση `studentlab` (`mysql -u studentlab -p studentlab`, όπως στην
[ενότητα 3 του lab-db](lab-db.md#3-δημιουργία-βάσης-και-χρήστη)) και τρέξτε:

```sql
CREATE TABLE users (
    id            INT          PRIMARY KEY AUTO_INCREMENT,
    username      VARCHAR(50)  NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    role          VARCHAR(20)  NOT NULL DEFAULT 'USER',
    CHECK (role IN ('USER', 'ADMIN'))
);
```

- **`username ... UNIQUE`**: δύο χρήστες δεν μπορούν να έχουν το ίδιο username. Ο controller της εγγραφής το
  ελέγχει κι αυτός, αλλά η βάση είναι ο **τελικός** έλεγχος (όπως με τον ΑΜ στο lab-db).
- **`password_hash`**, όχι `password`: το όνομα της στήλης λέει τι περιέχει. Κανείς δεν θα μπει στον πειρασμό να
  γράψει εκεί έναν κωδικό σε απλό κείμενο.
- **`VARCHAR(255)`**: το hash του bcrypt έχει 60 χαρακτήρες. Αφήνουμε περιθώριο, για να μπορούμε στο μέλλον να
  αλλάξουμε αλγόριθμο (π.χ. Argon2, με μεγαλύτερα hashes) χωρίς `ALTER TABLE`.
- **`role ... DEFAULT 'USER'`**: κάθε νέος χρήστης είναι απλός χρήστης. Διαχειριστή τον κάνουμε με το χέρι
  ([ενότητα 20](#20-επέκταση-ρόλοι-και-403)).

Αυτή τη φορά **δεν** βάζουμε `INSERT` με αρχικούς χρήστες. Το hash του κωδικού το υπολογίζει η **Java**
([ενότητα 13](#13-hash-κωδικών-η-passwordhasher)), οπότε τους χρήστες τους δημιουργούμε από τη φόρμα εγγραφής.

---

## 12. Η κλάση User

Στο package `model`, νέα κλάση `User`:

**Αρχείο:** `src/main/java/gr/uniwa/ice/studentlab/model/User.java`

```java
package gr.uniwa.ice.studentlab.model;

import java.io.Serializable;

// Ένας χρήστης της εφαρμογής. Μπαίνει στο session, γι' αυτό είναι Serializable (ενότητα 3.4).
public class User implements Serializable {

    private int id;
    private String username;
    private String passwordHash;   // ΠΟΤΕ ο ίδιος ο κωδικός: μόνο το hash του (ενότητα 7.2)
    private String role;           // "USER" ή "ADMIN"

    public User(int id, String username, String passwordHash, String role) {
        this.id = id;
        this.username = username;
        this.passwordHash = passwordHash;
        this.role = role;
    }

    public int getId() {
        return id;
    }

    public String getUsername() {
        return username;
    }

    public String getPasswordHash() {
        return passwordHash;
    }

    public String getRole() {
        return role;
    }

    public boolean isAdmin() {
        return "ADMIN".equals(role);
    }

    // Για εμφάνιση και logs. ΧΩΡΙΣ το passwordHash.
    @Override
    public String toString() {
        return username + " (" + role + ")";
    }
}
```

- **`implements Serializable`**: το `Serializable` δεν έχει καμία μέθοδο. Είναι ένα «σήμα» που λέει στη Java ότι
  επιτρέπεται να μετατραπεί το αντικείμενο σε bytes και πίσω. Ο Tomcat το χρειάζεται αν τα sessions γράφονται σε
  αρχείο ή σε βάση, ή μοιράζονται ανάμεσα σε servers (3.4). Στο lab δεν το κάνουμε, αλλά ό,τι μπαίνει σε session
  καλό είναι να είναι `Serializable`.
- **`isAdmin()`**: ένας getter για `boolean` μπορεί να λέγεται `isXxx()` αντί για `getXxx()`. Στο EL γράφουμε
  `${user.admin}` και καλείται η `isAdmin()`.
- **`toString()`**: θα δούμε τον χρήστη να τυπώνεται σε logs και σελίδες. Προσέχουμε να **μην** περιέχει το hash.

---

## 13. Hash κωδικών: η PasswordHasher

Για το hash των κωδικών χρησιμοποιούμε **bcrypt** (ενότητα 7.2), μέσω της μικρής βιβλιοθήκης **jBCrypt**. Όπως με
τον MySQL driver στο lab-db, την προσθέτουμε στο `pom.xml`, μέσα στο `<dependencies>`:

**Αρχείο:** `pom.xml`

```xml
    <!-- jBCrypt: hash κωδικών με bcrypt -->
    <dependency>
      <groupId>org.mindrot</groupId>
      <artifactId>jbcrypt</artifactId>
      <version>0.4</version>
    </dependency>
```

Χωρίς `<scope>provided</scope>`: ο Tomcat δεν έχει τη βιβλιοθήκη, οπότε πρέπει να μπει μέσα στο `.war`
(`WEB-INF/lib`). Μετά την αλλαγή, δεξί κλικ στο project → **Build** (ή **Reload POM**), για να την κατεβάσει το Maven.

Φτιάξτε ένα νέο package `security` και μέσα την κλάση:

**Αρχείο:** `src/main/java/gr/uniwa/ice/studentlab/security/PasswordHasher.java`

```java
package gr.uniwa.ice.studentlab.security;

import java.nio.charset.StandardCharsets;
import org.mindrot.jbcrypt.BCrypt;

// Hash κωδικών με bcrypt (βιβλιοθήκη jBCrypt).
// Το αποθηκευμένο String περιέχει τα πάντα: αλγόριθμο, cost, salt και hash, π.χ. $2a$12$<salt><hash>.
public class PasswordHasher {

    private static final int COST = 12;          // 2^12 = 4096 γύροι. +1 στο cost = διπλάσιος χρόνος.
    public static final int MAX_BYTES = 72;      // το bcrypt αγνοεί ό,τι υπάρχει μετά τα 72 bytes

    // κωδικός → "$2a$12$...", για αποθήκευση στη βάση
    public static String hash(String password) {
        return BCrypt.hashpw(password, BCrypt.gensalt(COST));   // gensalt: νέο τυχαίο salt κάθε φορά
    }

    // Ταιριάζει ο κωδικός με το αποθηκευμένο hash;
    public static boolean verify(String password, String stored) {
        try {
            return BCrypt.checkpw(password, stored);
        } catch (IllegalArgumentException e) {
            return false;   // το stored δεν είναι hash του bcrypt (π.χ. παλιός χρήστης με SHA2)
        }
    }

    // Χωράει ο κωδικός στο όριο του bcrypt; Μετράμε bytes, όχι χαρακτήρες.
    public static boolean isTooLong(String password) {
        return password.getBytes(StandardCharsets.UTF_8).length > MAX_BYTES;
    }
}
```

Δύο μέθοδοι, μία για κάθε φορά που χρειαζόμαστε τον κωδικό:

```mermaid
flowchart LR
    subgraph Εγγραφή
        P1["κωδικός"] --> H["hash()"]
        R["τυχαίο salt"] --> H
        H --> DB[("users.password_hash<br/>$2a$12$salt hash")]
    end
    subgraph Login
        P2["κωδικός που έδωσε"] --> V["verify()"]
        DB --> V
        V --> OK{"ίδιο hash;"}
    end
```

- **Εγγραφή, `hash()`:** η `BCrypt.gensalt(12)` φτιάχνει ένα τυχαίο salt (με `SecureRandom`, μια γεννήτρια τυχαίων
  αριθμών κατάλληλη για κρυπτογραφία), και η `hashpw` υπολογίζει το bcrypt. Επιστρέφει **ένα** String 60
  χαρακτήρων, που περιέχει ό,τι χρειάζεται για τον έλεγχο:

  ```
  $2a$12$R9h/cIPz0gi.URNNX3kh2OPST9/PgBkqquzi.Ss7KIUgO2t0jWMUW
   └┘ └┘ └─────────┬──────────┘└──────────────┬──────────────┘
   │  │            │                          │
   │  │            │                          └─ hash (31 χαρακτήρες)
   │  │            └─ salt (22 χαρακτήρες)
   │  └─ cost: 2^12 γύροι
   └─ αλγόριθμος: bcrypt (έκδοση 2a)
  ```

- **Login, `verify()`:** η `checkpw` διαβάζει από το αποθηκευμένο String το cost και το salt, ξαναϋπολογίζει το
  bcrypt με τον κωδικό που έδωσε ο χρήστης και το **ίδιο** salt, και συγκρίνει. Ίδιος κωδικός και ίδιο salt δίνουν
  ίδιο hash. Η σύγκριση γίνεται σε **σταθερό χρόνο**: κοιτάζει πάντα όλους τους χαρακτήρες, ώστε από τον χρόνο
  απάντησης να μη μαθαίνει κανείς πόσοι ταιριάζουν.
- **Γιατί το `try`/`catch`;** Αν στη στήλη υπάρχει κάτι που δεν είναι hash του bcrypt, η `checkpw` πετάει
  `IllegalArgumentException`. Για εμάς αυτό σημαίνει απλώς «ο κωδικός δεν ταιριάζει», όχι σελίδα λάθους 500.
- **Γιατί το cost είναι μέσα στο hash;** Οι υπολογιστές γίνονται γρηγορότεροι, και σε λίγα χρόνια το 12 θα πρέπει να
  γίνει 13 ή 14. Επειδή κάθε hash «θυμάται» με ποιο cost φτιάχτηκε, οι παλιοί χρήστες συνεχίζουν να κάνουν login
  κανονικά, και οι νέοι παίρνουν τη νέα τιμή. Οι παλιοί όμως κρατούν το παλιό, πιο αδύναμο cost μέχρι να αλλάξουν
  κωδικό. Πώς αναβαθμίζονται χωρίς να το καταλάβουν, στην [άσκηση 9](#ασκήσεις).
- **`isTooLong()`:** το bcrypt χρησιμοποιεί μόνο τα πρώτα **72 bytes** του κωδικού και αγνοεί **σιωπηλά** τα
  υπόλοιπα: δεν πετάει exception και δεν προειδοποιεί. Τι σημαίνει αυτό στην πράξη:

  - Ένας χρήστης διαλέγει μια μεγάλη φράση για κωδικό, π.χ. 80 χαρακτήρες, πιστεύοντας ότι όσο μεγαλύτερη τόσο
    πιο ασφαλής. Το bcrypt κάνει hash **μόνο** τους πρώτους 72. Το login πετυχαίνει με **οποιονδήποτε** κωδικό
    ξεκινά με αυτούς τους 72, ό,τι κι αν ακολουθεί. Οι τελευταίοι 8 χαρακτήρες, που ο χρήστης θεωρεί μέρος του
    μυστικού, δεν μετράνε καθόλου.
  - Το χειρότερο είναι ότι ο χρήστης **δεν** το μαθαίνει ποτέ: η εγγραφή πετυχαίνει, το login πετυχαίνει, όλα
    φαίνονται κανονικά.

  Το όριο μετριέται σε **bytes**, όχι σε χαρακτήρες, γιατί το bcrypt δουλεύει με τα bytes του κωδικού σε UTF‑8. Ένα
  λατινικό γράμμα είναι 1 byte, ένα ελληνικό 2, ένα emoji 4. Έτσι το όριο είναι 72 λατινικοί χαρακτήρες, αλλά μόνο
  36 ελληνικοί. Γι' αυτό η `isTooLong()` μετρά `getBytes(UTF_8).length` και όχι `length()`: ένας κωδικός 40 ελληνικών
  χαρακτήρων έχει `length()` 40, που φαίνεται μικρότερο από το 72, αλλά είναι 80 bytes.

  Η λύση που διαλέξαμε: **αν ο κωδικός δεν χωράει, το λέμε στον χρήστη**. Στην εγγραφή (15.1) ένας κωδικός πάνω από
  72 bytes απορρίπτεται με μήνυμα, και ο χρήστης διαλέγει έναν μικρότερο που μετρά **ολόκληρος**. Δεν τον κόβουμε
  μόνοι μας στα 72 bytes: θα ήταν το ίδιο πρόβλημα, απλώς σε δικό μας κώδικα. Στο login δεν χρειάζεται έλεγχος,
  γιατί κανένας αποθηκευμένος κωδικός δεν είναι μεγαλύτερος από 72 bytes.

  > Μεγάλες εφαρμογές που θέλουν να δέχονται κωδικούς οποιουδήποτε μήκους κάνουν πρώτα ένα γρήγορο hash του κωδικού
  > (π.χ. SHA‑256, που βγάζει πάντα 32 bytes) και δίνουν **αυτό** στο bcrypt. Ή χρησιμοποιούν αλγόριθμο χωρίς τέτοιο
  > όριο, όπως Argon2 ή PBKDF2. Για το lab, ένα όριο 72 bytes αρκεί.

> **Τι είναι το cost.** Το bcrypt επαναλαμβάνει το βαρύ κομμάτι του υπολογισμού **2^cost** φορές. Το cost δεν είναι
> λοιπόν ο αριθμός των επαναλήψεων, αλλά ο **εκθέτης** του: είναι το «κουμπί» που κάνει τον αλγόριθμο **σκόπιμα
> αργό** (7.2, σημείο 2). Κάθε +1 **διπλασιάζει** τον χρόνο. Μετρημένο με την jBCrypt σε έναν μέσο υπολογιστή
> γραφείου (Intel i5‑10500):
>
> | cost | επαναλήψεις (2^cost) | ένα `hash()` ή `verify()` |
> |------|----------------------|---------------------------|
> | 10 (η προεπιλογή της jBCrypt) | 1.024 | ~55 ms |
> | 11 | 2.048 | ~110 ms |
> | **12 (εμείς)** | **4.096** | **~220 ms** |
> | 13 | 8.192 | ~440 ms |
> | 14 | 16.384 | ~880 ms |
>
> - **Για τον χρήστη:** ένα login κοστίζει περίπου ένα τέταρτο του δευτερολέπτου, μία φορά. Θα το καταλάβετε, αλλά
>   δεν ενοχλεί.
> - **Για τον επιτιθέμενο** που έκλεψε τη βάση: **κάθε** κωδικός που δοκιμάζει κοστίζει τον ίδιο χρόνο. Μια κάρτα
>   γραφικών που υπολογίζει δισεκατομμύρια SHA‑256 το δευτερόλεπτο, με bcrypt cost 12 φτάνει μόλις μερικές
>   χιλιάδες. Και επειδή κάθε χρήστης έχει άλλο salt, η δουλειά ξαναγίνεται από την αρχή για κάθε χρήστη.
> - **Πώς διαλέγουμε:** το μεγαλύτερο cost που αντέχει ο server, με στόχο περίπου 250 ms ανά login, μετρημένο στον
>   **δικό του** επεξεργαστή. Όχι πολύ μεγαλύτερο: όσο διαρκεί ένα login, κρατά απασχολημένο έναν πυρήνα της CPU.
>   Με cost 14, 100 ταυτόχρονα login δεσμεύουν όλους τους πυρήνες για αρκετά δευτερόλεπτα, και κάποιος που στέλνει
>   μαζικά αιτήματα login μπορεί να καθυστερήσει την εφαρμογή για όλους.

> **Χωρίς βιβλιοθήκη;** Η Java έχει ήδη τον αλγόριθμο **PBKDF2** στο πακέτο `javax.crypto`
> (`SecretKeyFactory.getInstance("PBKDF2WithHmacSHA256")`). Δεν χρειάζεται dependency, αλλά το salt, τις επαναλήψεις
> και τη μορφή του αποθηκευμένου String τα φτιάχνουμε μόνοι μας. Η λογική είναι ίδια: `hash()` στην εγγραφή,
> `verify()` στο login, salt μέσα στο αποθηκευμένο String.

---

## 14. Το UserRepository

Στο package `repository`, όπως το `StudentRepository`:

**Αρχείο:** `src/main/java/gr/uniwa/ice/studentlab/repository/UserRepository.java`

```java
package gr.uniwa.ice.studentlab.repository;

import gr.uniwa.ice.studentlab.model.User;
import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;

public class UserRepository {

    // SELECT με βάση το username. Επιστρέφει null αν δεν υπάρχει.
    public static User findByUsername(String username) {
        String sql = "SELECT id, username, password_hash, role FROM users WHERE username = ?";

        try (Connection conn = DatabaseConnection.getConnection();
             PreparedStatement ps = conn.prepareStatement(sql)) {

            ps.setString(1, username);
            try (ResultSet rs = ps.executeQuery()) {
                if (rs.next()) {
                    return new User(
                            rs.getInt("id"),
                            rs.getString("username"),
                            rs.getString("password_hash"),
                            rs.getString("role"));
                }
                return null;
            }

        } catch (SQLException e) {
            throw new RuntimeException("Αποτυχία ανάγνωσης χρήστη " + username, e);
        }
    }

    // INSERT νέου χρήστη. Ο κωδικός έρχεται ΗΔΗ ως hash. Ο ρόλος μπαίνει από τη βάση (DEFAULT 'USER').
    public static void save(String username, String passwordHash) {
        String sql = "INSERT INTO users (username, password_hash) VALUES (?, ?)";

        try (Connection conn = DatabaseConnection.getConnection();
             PreparedStatement ps = conn.prepareStatement(sql)) {

            ps.setString(1, username);
            ps.setString(2, passwordHash);
            ps.executeUpdate();

        } catch (SQLException e) {
            throw new RuntimeException("Αποτυχία αποθήκευσης χρήστη " + username, e);
        }
    }
}
```

Τίποτα καινούργιο σε σχέση με το [StudentRepository](lab-db.md#10-το-studentrepository-με-jdbc): `PreparedStatement`,
try‑with‑resources, `RuntimeException` με το αρχικό λάθος μέσα. Το σημαντικό είναι τι **δεν** υπάρχει:

- **Κανένα `WHERE password = ?`.** Δεν ζητάμε από τη βάση «βρες χρήστη με αυτό το username **και** αυτόν τον
  κωδικό». Δεν γίνεται: για να υπολογίσουμε το hash του κωδικού χρειαζόμαστε το **salt** του χρήστη, που είναι
  αποθηκευμένο στη βάση. Οπότε φέρνουμε τον χρήστη **μόνο** με το username, και τον κωδικό τον ελέγχει η Java με
  την `verify()`.
- **Κανένας κωδικός στην SQL.** Ο κωδικός δεν φτάνει ποτέ στη MySQL, ούτε καν μέσα σε `SHA2(?, 256)`. Στη βάση
  πηγαίνει μόνο το hash.

---

## 15. Εγγραφή χρήστη

### 15.1 Ο controller

**Αρχείο:** `src/main/java/gr/uniwa/ice/studentlab/controller/RegisterController.java`

```java
package gr.uniwa.ice.studentlab.controller;

import gr.uniwa.ice.studentlab.repository.UserRepository;
import gr.uniwa.ice.studentlab.security.PasswordHasher;
import jakarta.servlet.ServletException;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.HttpServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import java.io.IOException;
import java.util.LinkedHashMap;
import java.util.Map;

@WebServlet("/register")
public class RegisterController extends HttpServlet {

    // GET /register → η κενή φόρμα εγγραφής
    @Override
    protected void doGet(HttpServletRequest request, HttpServletResponse response)
            throws ServletException, IOException {
        request.getRequestDispatcher("/WEB-INF/views/register.jsp").forward(request, response);
    }

    // POST /register → δημιουργία λογαριασμού
    @Override
    protected void doPost(HttpServletRequest request, HttpServletResponse response)
            throws ServletException, IOException {

        // 1. Τα πεδία. Τον κωδικό ΔΕΝ τον κάνουμε trim: τα κενά είναι μέρος του κωδικού.
        String username = trim(request.getParameter("username"));
        String password = nullToEmpty(request.getParameter("password"));
        String password2 = nullToEmpty(request.getParameter("password2"));

        // 2. Έλεγχοι
        Map<String, String> errors = new LinkedHashMap<>();
        if (!username.matches("[A-Za-z0-9_.]{3,50}")) {
            errors.put("username", "3 έως 50 χαρακτήρες: λατινικά γράμματα, αριθμοί, _ και τελεία.");
        } else if (UserRepository.findByUsername(username) != null) {
            errors.put("username", "Το username χρησιμοποιείται ήδη.");
        }
        if (password.length() < 8) {
            errors.put("password", "Ο κωδικός πρέπει να έχει τουλάχιστον 8 χαρακτήρες.");
        } else if (PasswordHasher.isTooLong(password)) {
            errors.put("password", "Ο κωδικός είναι πολύ μεγάλος (έως 72 λατινικοί ή 36 ελληνικοί χαρακτήρες).");
        } else if (!password.equals(password2)) {
            errors.put("password2", "Οι δύο κωδικοί δεν είναι ίδιοι.");
        }

        if (!errors.isEmpty()) {
            request.setAttribute("errors", errors);
            request.getRequestDispatcher("/WEB-INF/views/register.jsp").forward(request, response);
            return;
        }

        // 3. Στη βάση πηγαίνει μόνο το hash, και redirect στο login (Post/Redirect/Get)
        UserRepository.save(username, PasswordHasher.hash(password));
        response.sendRedirect(request.getContextPath() + "/login?registered");
    }

    private String trim(String value) {
        return value == null ? "" : value.trim();
    }

    private String nullToEmpty(String value) {
        return value == null ? "" : value;
    }
}
```

Η δομή είναι ίδια με τον `StudentFormController`: GET δείχνει τη φόρμα, POST ελέγχει, και είτε ξαναδείχνει τη φόρμα
με τα λάθη (`errors`) είτε αποθηκεύει και κάνει redirect. Τα καινούργια:

- **Δύο πεδία κωδικού.** Ο χρήστης δεν βλέπει τι γράφει, οπότε ζητάμε τον κωδικό δύο φορές για να πιάσουμε ένα
  τυπογραφικό λάθος.
- **`username.matches("[A-Za-z0-9_.]{3,50}")`**: μια *regular expression*: «από 3 έως 50 χαρακτήρες, καθένας από
  αυτούς». Το 50 ταιριάζει με το `VARCHAR(50)` του πίνακα.
- **`PasswordHasher.isTooLong(password)`**: το όριο των 72 bytes του bcrypt (13). Χωρίς αυτόν τον έλεγχο, ένας
  πολύ μεγάλος κωδικός θα κοβόταν σιωπηλά, και ο χρήστης θα μπορούσε να κάνει login γράφοντας μόνο την αρχή του.
- **`PasswordHasher.hash(password)`**: η **μόνη** γραμμή όπου ο κωδικός «αγγίζει» κάτι που αποθηκεύεται.
- **`/login?registered`**: μια παράμετρος χωρίς τιμή, μόνο για να ξέρει η σελίδα του login να γράψει «ο λογαριασμός
  δημιουργήθηκε».

> **Το «χρησιμοποιείται ήδη» δεν είναι user enumeration;** Είναι: από τη φόρμα εγγραφής μαθαίνει κανείς αν υπάρχει
> ένα username. Στην εγγραφή όμως δεν γίνεται αλλιώς, αφού ο χρήστης πρέπει να μάθει γιατί δεν μπορεί να πάρει αυτό
> το όνομα. Στο **login**, όπου δεν υπάρχει τέτοιος λόγος, το μήνυμα θα είναι ίδιο και στις δύο περιπτώσεις.

### 15.2 Η JSP

**Αρχείο:** `src/main/webapp/WEB-INF/views/register.jsp`

```jsp
<%@ page contentType="text/html; charset=UTF-8" pageEncoding="UTF-8" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<c:set var="pageTitle" value="Εγγραφή"/>
<%@ include file="/WEB-INF/views/header.jspf" %>
    <h1>Εγγραφή</h1>

    <form method="post" action="${ctx}/register">
        <p>
            <label for="username">Username:</label>
            <input type="text" id="username" name="username" value="<c:out value='${param.username}'/>" required>
            <strong><c:out value="${errors.username}"/></strong>
        </p>
        <p>
            <label for="password">Κωδικός:</label>
            <input type="password" id="password" name="password" required>
            <strong><c:out value="${errors.password}"/></strong>
        </p>
        <p>
            <label for="password2">Ξανά ο κωδικός:</label>
            <input type="password" id="password2" name="password2" required>
            <strong><c:out value="${errors.password2}"/></strong>
        </p>
        <p>
            <button type="submit">Δημιουργία λογαριασμού</button>
        </p>
    </form>

    <p>Έχετε ήδη λογαριασμό; <a href="${ctx}/login">Σύνδεση</a></p>
<%@ include file="/WEB-INF/views/footer.jspf" %>
```

- Το `${ctx}` το ορίζει το `header.jspf` ([13.8 του lab-db](lab-db.md#138-κοινό-μενού-σε-όλες-τις-σελίδες-τα-jspf)),
  και επειδή το `include` είναι copy‑paste, το έχει και η σελίδα.
- **`type="password"`**: ο browser δείχνει τελείες αντί για τους χαρακτήρες. Δεν κρυπτογραφεί τίποτα: ο κωδικός
  ταξιδεύει όπως είναι μέσα στο POST. Γι' αυτό τα πραγματικά sites είναι πάντα σε HTTPS.
- Όταν η φόρμα ξαναεμφανίζεται με λάθη, το username κρατά την τιμή του (`${param.username}`), αλλά οι κωδικοί
  **όχι**: δεν στέλνουμε ποτέ κωδικό πίσω μέσα σε HTML.

---

## 16. Login

### 16.1 Ο controller

**Αρχείο:** `src/main/java/gr/uniwa/ice/studentlab/controller/LoginController.java`

```java
package gr.uniwa.ice.studentlab.controller;

import gr.uniwa.ice.studentlab.model.User;
import gr.uniwa.ice.studentlab.repository.UserRepository;
import gr.uniwa.ice.studentlab.security.PasswordHasher;
import jakarta.servlet.ServletException;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.HttpServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import jakarta.servlet.http.HttpSession;
import java.io.IOException;

@WebServlet("/login")
public class LoginController extends HttpServlet {

    // GET /login → η φόρμα σύνδεσης
    @Override
    protected void doGet(HttpServletRequest request, HttpServletResponse response)
            throws ServletException, IOException {
        request.getRequestDispatcher("/WEB-INF/views/login.jsp").forward(request, response);
    }

    // POST /login → έλεγχος στοιχείων και σύνδεση
    @Override
    protected void doPost(HttpServletRequest request, HttpServletResponse response)
            throws ServletException, IOException {

        String username = request.getParameter("username");
        String password = request.getParameter("password");

        // 1. Authentication: υπάρχει ο χρήστης ΚΑΙ ταιριάζει ο κωδικός;
        User user = null;
        if (username != null && password != null) {
            user = UserRepository.findByUsername(username.trim());
            if (user != null && !PasswordHasher.verify(password, user.getPasswordHash())) {
                user = null;
            }
        }

        // 2. Αποτυχία: ΙΔΙΟ μήνυμα είτε δεν υπάρχει ο χρήστης είτε ο κωδικός είναι λάθος (ενότητα 7)
        if (user == null) {
            request.setAttribute("error", "Λάθος username ή κωδικός.");
            request.getRequestDispatcher("/WEB-INF/views/login.jsp").forward(request, response);
            return;
        }

        // 3. Επιτυχία. Πρώτα session (νέο ή υπάρχον), μετά ΝΕΟ ID: προστασία από session fixation (7.1)
        HttpSession session = request.getSession();
        request.changeSessionId();
        session.setAttribute("user", user);

        // 4. Πού πάμε; Στη σελίδα που ζητούσε πριν τον στείλει εδώ το φίλτρο, αλλιώς στη λίστα.
        String returnTo = (String) session.getAttribute("returnTo");
        session.removeAttribute("returnTo");
        if (returnTo == null) {
            returnTo = request.getContextPath() + "/students";
        }
        response.sendRedirect(returnTo);
    }
}
```

Βήμα‑βήμα η `doPost`:

1. **Authentication.** Βρίσκουμε τον χρήστη με το username και ελέγχουμε τον κωδικό με την `verify()`. Αν κάτι από
   τα δύο αποτύχει, το `user` μένει `null`.
2. **Αποτυχία.** Ένα μήνυμα, **το ίδιο** για «δεν υπάρχει» και «λάθος κωδικός». Forward πίσω στη φόρμα, όπως κάθε
   φόρμα με λάθη. Εδώ το forward είναι σωστό: δεν άλλαξε τίποτα στον server.
3. **Επιτυχία: το session.** Τρεις γραμμές, με **αυτή** τη σειρά:
   - `request.getSession()`: φέρνει το session του browser, ή φτιάχνει νέο αν δεν υπάρχει.
   - `request.changeSessionId()`: του δίνει **νέο ID**, κρατώντας ό,τι είχε μέσα (session fixation, 7.1). Αν δεν
     υπάρχει καθόλου session, η `changeSessionId()` πετά `IllegalStateException`: γι' αυτό καλούμε **πρώτα** την
     `getSession()`.
   - `session.setAttribute("user", user)`: από αυτή τη στιγμή ο browser θεωρείται **συνδεδεμένος**. Για την
     υπόλοιπη εφαρμογή, «συνδεδεμένος» σημαίνει ακριβώς αυτό: *το session έχει attribute `user`*.
4. **Redirect.** Αν ο χρήστης ήρθε εδώ επειδή το φίλτρο τον έδιωξε από μια σελίδα (π.χ. `/students/new`), το φίλτρο
   έχει γράψει αυτή τη σελίδα στο session ως `returnTo` ([ενότητα 18](#18-το-authenticationfilter)). Τον στέλνουμε
   εκεί και σβήνουμε το `returnTo`, που δεν χρειάζεται πια. Αλλιώς, στη λίστα φοιτητών.

> **Γιατί redirect και όχι forward στη λίστα;** Μετά από ένα POST που **αλλάζει** κάτι (εδώ: το session), κάνουμε
> πάντα redirect (Post/Redirect/Get). Με forward, η γραμμή διευθύνσεων θα έδειχνε `/login`, και ένα refresh θα
> ξανάστελνε τη φόρμα με τον κωδικό.

> **Γιατί δεν κάνουμε και `request.setAttribute("user", user)`;** Στο παλιό υλικό θα το δείτε μαζί με το
> `session.setAttribute`. Δεν χρειάζεται: το EL βρίσκει το `${user}` και στο session (ενότητα 4). Και μετά από
> redirect, ένα request attribute ούτως ή άλλως χάνεται.

> Το `returnTo` το γράφει **μόνο** ο server (το φίλτρο). Δεν το παίρνουμε ποτέ από παράμετρο του URL (π.χ.
> `/login?returnTo=...`): τότε κάποιος θα μπορούσε να στείλει ένα link στο **δικό μας** login που μετά το login
> οδηγεί σε ένα **δικό του** site (*open redirect*).

### 16.2 Η JSP

**Αρχείο:** `src/main/webapp/WEB-INF/views/login.jsp`

```jsp
<%@ page contentType="text/html; charset=UTF-8" pageEncoding="UTF-8" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<c:set var="pageTitle" value="Σύνδεση"/>
<%@ include file="/WEB-INF/views/header.jspf" %>
    <h1>Σύνδεση</h1>

    <c:if test="${param.registered != null}">
        <p>Ο λογαριασμός δημιουργήθηκε. Συνδεθείτε με τα στοιχεία σας.</p>
    </c:if>
    <c:if test="${not empty error}">
        <p><strong><c:out value="${error}"/></strong></p>
    </c:if>

    <form method="post" action="${ctx}/login">
        <p>
            <label for="username">Username:</label>
            <input type="text" id="username" name="username" value="<c:out value='${param.username}'/>"
                   required autofocus>
        </p>
        <p>
            <label for="password">Κωδικός:</label>
            <input type="password" id="password" name="password" required>
        </p>
        <p>
            <button type="submit">Σύνδεση</button>
        </p>
    </form>

    <p>Δεν έχετε λογαριασμό; <a href="${ctx}/register">Εγγραφή</a></p>
<%@ include file="/WEB-INF/views/footer.jspf" %>
```

- **`${param.registered != null}`**: το `?registered` δεν έχει τιμή, άρα η παράμετρος είναι το κενό String `""`.
  Το `not empty` θα το θεωρούσε «άδειο», οπότε ελέγχουμε αν **υπάρχει** (`!= null`).
- **`autofocus`**: ο κέρσορας είναι στο username μόλις ανοίξει η σελίδα.

---

## 17. Logout και το μενού

### 17.1 Ο controller

**Αρχείο:** `src/main/java/gr/uniwa/ice/studentlab/controller/LogoutController.java`

```java
package gr.uniwa.ice.studentlab.controller;

import jakarta.servlet.ServletException;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.HttpServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import jakarta.servlet.http.HttpSession;
import java.io.IOException;

@WebServlet("/logout")
public class LogoutController extends HttpServlet {

    // POST /logout → τέλος του session. Μόνο POST: ένα link (GET) θα μπορούσε να το καλέσει οποιοδήποτε site.
    @Override
    protected void doPost(HttpServletRequest request, HttpServletResponse response)
            throws ServletException, IOException {

        HttpSession session = request.getSession(false);   // false: αν δεν υπάρχει, μη φτιάξεις καινούργιο
        if (session != null) {
            session.invalidate();                           // σβήνει τα attributes, το ID δεν ισχύει πια
        }
        response.sendRedirect(request.getContextPath() + "/login");
    }
}
```

- **`getSession(false)`** και έλεγχος για `null` **πριν** από οτιδήποτε άλλο. Αν καλούσαμε π.χ.
  `session.getAttribute(...)` πριν από τον έλεγχο, ένα logout χωρίς session θα έβγαζε `NullPointerException`.
- **`invalidate()`**: σβήνει όλα τα attributes και καταργεί το ID. Το cookie `JSESSIONID` μένει στον browser, αλλά
  πλέον δεν αντιστοιχεί σε τίποτα· στο επόμενο request ο Tomcat θα φτιάξει νέο, άδειο session.
- **Μόνο `doPost`.** Δεν γράψαμε `doGet`, οπότε ένα GET στο `/logout` παίρνει **405 Method Not Allowed** από την
  ίδια την `HttpServlet`. Γιατί όχι GET; Γιατί ένα GET το προκαλεί κάθε `<img src="...">` ή link, από οποιοδήποτε
  site. Ο κανόνας είναι γενικός: **ό,τι αλλάζει κατάσταση, γίνεται με POST**.

### 17.2 Το μενού

Το logout είναι POST, άρα χρειάζεται μια **φόρμα** με κουμπί, όχι ένα `<a href>`. Τη βάζουμε στο μενού, μαζί με το
όνομα του συνδεδεμένου χρήστη. Αλλάζουμε μόνο το `<nav>` του `header.jspf`:

**Αρχείο:** `src/main/webapp/WEB-INF/views/header.jspf`

```jsp
    <nav>
        <a href="${ctx}/"><strong>Student Lab</strong></a> |
        <a href="${ctx}/students">Φοιτητές</a> |
        <a href="${ctx}/students/new">Νέος φοιτητής</a> |
        <a href="${ctx}/courses">Μαθήματα</a> |
        <a href="${ctx}/courses/new">Νέο μάθημα</a>
        <c:choose>
            <c:when test="${not empty sessionScope.user}">
                | Συνδεδεμένος: <strong><c:out value="${sessionScope.user.username}"/></strong>
                <form method="post" action="${ctx}/logout" style="display: inline">
                    <button type="submit">Αποσύνδεση</button>
                </form>
            </c:when>
            <c:otherwise>
                | <a href="${ctx}/login">Σύνδεση</a>
                | <a href="${ctx}/register">Εγγραφή</a>
            </c:otherwise>
        </c:choose>
    </nav>
```

- **`${sessionScope.user}`** αντί για σκέτο `${user}`: θα δούλευε και το δεύτερο (ενότητα 4), αλλά αν κάποτε ένας
  controller έβαζε στο request ένα **άλλο** attribute με όνομα `user` (π.χ. «ο χρήστης που επεξεργάζομαι»), το EL θα
  έβρισκε **εκείνο** πρώτο. Με το `sessionScope` λέμε ακριβώς πού να ψάξει.
- **`style="display: inline"`**: μια φόρμα είναι από προεπιλογή *block* (ξεκινά σε νέα γραμμή). Έτσι το κουμπί
  κάθεται στην ίδια γραμμή με τα links.
- Το μενού είναι σε **όλες** τις σελίδες, άρα και στη `login.jsp` και στη `register.jsp`. Εκεί ο χρήστης δεν είναι
  συνδεδεμένος, οπότε βλέπει «Σύνδεση | Εγγραφή».

Στο `index.html`, που είναι στατικό και δεν έχει μενού, τα links για σύνδεση και εγγραφή τα βάλαμε ήδη στην
[ενότητα 10.2](#102-η-αρχική-σελίδα).

---

## 18. Το AuthenticationFilter

Μέχρι εδώ μπορούμε να κάνουμε login και logout, αλλά δεν **κλειδώσαμε** τίποτα: η λίστα φοιτητών ανοίγει και χωρίς
login. Αυτή τη δουλειά την κάνει ένα **φίλτρο**.

### 18.1 Τι είναι ένα φίλτρο

Ένα **φίλτρο** (`Filter`) είναι μια κλάση που ο Tomcat καλεί **πριν** από τον controller, για κάθε request που
ταιριάζει με το URL pattern του. Το φίλτρο αποφασίζει:

- είτε να αφήσει το request να συνεχίσει, καλώντας **`chain.doFilter(request, response)`**,
- είτε να το σταματήσει, στέλνοντας μόνο του την απάντηση (redirect, σελίδα λάθους) και **χωρίς** να καλέσει το
  `chain.doFilter`. Τότε ο controller δεν εκτελείται ποτέ.

Μπορεί να υπάρχουν πολλά φίλτρα το ένα πίσω από το άλλο: μια **αλυσίδα** (*filter chain*). Το `chain.doFilter` σημαίνει
«δώσ' το στον επόμενο»: στο επόμενο φίλτρο, ή στον controller αν δεν υπάρχει άλλο.

```mermaid
flowchart LR
    B["Browser"] -->|request| F1["Φίλτρο 1"]
    F1 -->|chain.doFilter| F2["Φίλτρο 2"]
    F2 -->|chain.doFilter| C["Controller"]
    C --> J["JSP"]
    F1 -.->|"σταματά: redirect / λάθος"| B
```

Εκτός από authentication, με φίλτρα γίνονται συνήθως: logging κάθε request, συμπίεση των απαντήσεων, headers
ασφαλείας, ρύθμιση του encoding. Παντού η ιδέα είναι η ίδια: κάτι που αφορά **πολλά** URLs γράφεται σε **ένα**
σημείο.

### 18.2 Ο κώδικας

Νέο package `filter`. Μια **απλή** Java class (όχι **New → Filter** του NetBeans, που γεμίζει την κλάση με κώδικα που
δεν χρειαζόμαστε):

**Αρχείο:** `src/main/java/gr/uniwa/ice/studentlab/filter/AuthenticationFilter.java`

```java
package gr.uniwa.ice.studentlab.filter;

import gr.uniwa.ice.studentlab.model.User;
import jakarta.servlet.FilterChain;
import jakarta.servlet.ServletException;
import jakarta.servlet.annotation.WebFilter;
import jakarta.servlet.http.HttpFilter;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import jakarta.servlet.http.HttpSession;
import java.io.IOException;
import java.util.Set;

// Μπροστά από ΟΛΑ τα URLs της εφαρμογής ("/*"), εκτός από όσα είναι στο PUBLIC_PATHS
@WebFilter("/*")
public class AuthenticationFilter extends HttpFilter {

    // Σελίδες που ανοίγουν χωρίς login (χωρίς αυτές, κανείς δεν θα μπορούσε να συνδεθεί!)
    private static final Set<String> PUBLIC_PATHS = Set.of("/login", "/register", "/", "/index.html");

    @Override
    protected void doFilter(HttpServletRequest request, HttpServletResponse response, FilterChain chain)
            throws IOException, ServletException {

        // 1. Δημόσια σελίδα: περνάει χωρίς έλεγχο
        String path = request.getServletPath();
        if (PUBLIC_PATHS.contains(path)) {
            chain.doFilter(request, response);
            return;
        }

        // 2. Υπάρχει session με χρήστη; getSession(false): μόνο κοιτάμε, δεν φτιάχνουμε session.
        HttpSession session = request.getSession(false);
        User user = (session == null) ? null : (User) session.getAttribute("user");

        if (user != null) {
            chain.doFilter(request, response);   // συνδεδεμένος: συνέχεια στον controller
            return;
        }

        // 3. Δεν είναι συνδεδεμένος. Θυμόμαστε πού πήγαινε (μόνο για GET) και τον στέλνουμε στο login.
        if ("GET".equals(request.getMethod())) {
            String query = request.getQueryString();
            String target = request.getRequestURI() + (query == null ? "" : "?" + query);
            request.getSession().setAttribute("returnTo", target);
        }
        response.sendRedirect(request.getContextPath() + "/login");
    }
}
```

### 18.3 Τι κάνει, γραμμή‑γραμμή

- **`@WebFilter("/*")`**: όπως το `@WebServlet` για τους controllers. Το `/*` σημαίνει **κάθε** URL της εφαρμογής.
  Αντί να γράψουμε μια λίστα με ό,τι θέλει login (και να ξεχάσουμε κάποιο), κλειδώνουμε **τα πάντα** και ανοίγουμε
  ρητά τις λίγες εξαιρέσεις. Έτσι ένας **νέος** controller που θα γράψουμε αύριο είναι αυτόματα προστατευμένος.
- **`extends HttpFilter`**: η `HttpFilter` (από το Servlet 4.0) έχει μια `doFilter` που παίρνει κατευθείαν
  `HttpServletRequest` και `HttpServletResponse`. Στο παλιό υλικό θα δείτε `implements Filter`, με μια `doFilter`
  που παίρνει `ServletRequest` και κάνει cast:

  ```java
  public void doFilter(ServletRequest req, ServletResponse res, FilterChain chain) ... {
      HttpServletRequest request = (HttpServletRequest) req;
      HttpServletResponse response = (HttpServletResponse) res;
      ...
  ```

  Είναι το ίδιο πράγμα, απλώς η `HttpFilter` κάνει το cast για εμάς. Ούτε χρειάζεται να γράψουμε άδειες `init()` και
  `destroy()`: είναι πλέον προαιρετικές.
- **`PUBLIC_PATHS`**: χωρίς τα `/login` και `/register` το φίλτρο θα έστελνε το login… στο login, ξανά και ξανά. Για
  την αρχική σελίδα βάζουμε και το `/` και το `/index.html`.
- **`request.getServletPath()`**: το κομμάτι του URL **μετά** το context path, χωρίς το path info (όπως στο
  [lab-form](lab-form.md)). Για `/studentlab/login` είναι `/login`, για `/studentlab/students/21390001` είναι
  `/students`.
- **`getSession(false)`**: το φίλτρο τρέχει σε **κάθε** request. Αν καλούσε `getSession()`, θα δημιουργούσε ένα
  session για κάθε επισκέπτη, ακόμα και για όσους δεν θα κάνουν ποτέ login.
- **`returnTo`**: μόνο για GET. Μετά το login ο χρήστης ξαναβρίσκεται εκεί που πήγαινε. Για POST δεν έχει νόημα: τα
  δεδομένα της φόρμας έχουν ήδη χαθεί, και ένα redirect μετά το login θα γινόταν GET.
- **`sendRedirect` στο login**, και όχι `sendError(401)`: για τον λόγο της [ενότητας 6](#6-authentication-και-authorization).

> **Και οι JSP μέσα στο `WEB-INF`;** Δεν χρειάζεται να τις «προστατεύσουμε»: ο browser δεν μπορεί να τις ανοίξει
> απευθείας. Φτάνουμε σε αυτές μόνο με `forward` από έναν controller, και ο controller είναι ήδη πίσω από το φίλτρο.
> Γι' αυτό το φίλτρο τρέχει, από προεπιλογή, μόνο στα requests που έρχονται από τον browser (`REQUEST`) και **όχι**
> στα `forward`. Στο παλιό υλικό θα δείτε filter mappings σε `/WEB-INF/jsp/...`: δεν κάνουν τίποτα.

---

## 19. Εκτέλεση και δοκιμή

**Clean and Build** και **Run**. Κρατήστε ανοιχτά τα Developer Tools (F12) στην καρτέλα **Network**, με ενεργό το
**Preserve log** (Chrome) ή **Persist Logs** (Firefox), ώστε να φαίνονται και τα redirects.

1. **Το φίλτρο.** Ανοίξτε <http://localhost:8080/studentlab/students/new>. Καταλήγετε στο login. Στο Network βλέπετε
   δύο requests: το `/students/new` με **302** και `Location: /studentlab/login`, και μετά το `/login` με 200.
2. **Εγγραφή.** Πατήστε «Εγγραφή» και δοκιμάστε πρώτα λάθη: username `ab`, κωδικός `123`, διαφορετικοί κωδικοί.
   Μετά φτιάξτε τον χρήστη `maria` με κωδικό `secret123`. Καταλήγετε στο login με το μήνυμα «Ο λογαριασμός
   δημιουργήθηκε». Ξαναδοκιμάστε εγγραφή με `maria`: «Το username χρησιμοποιείται ήδη.»
3. **Τι αποθηκεύτηκε.** Φτιάξτε και έναν δεύτερο χρήστη, `nikos`, με τον **ίδιο** κωδικό `secret123`. Στη MySQL:

   ```sql
   SELECT id, username, password_hash, role FROM users;
   ```

   Θα δείτε κάτι σαν (τα hashes θα είναι άλλα, αφού το salt είναι τυχαίο):

   ![Αποτέλεσμα του SELECT στον πίνακα users: οι maria και nikos έχουν τον ίδιο κωδικό secret123, αλλά διαφορετικό salt και άρα διαφορετικό hash. Κάθε password_hash χωρίζεται σε αλγόριθμο και cost ($2a$12$), salt και hash](images/lab-auth-users-table.svg)

   Ίδιος κωδικός, **διαφορετικά** hashes: αυτό κάνει το salt. Ο κωδικός `secret123` δεν φαίνεται πουθενά.
4. **Λάθος login.** Δοκιμάστε `maria` με λάθος κωδικό, και ένα username που δεν υπάρχει. Το μήνυμα είναι **ίδιο**.
5. **Σωστό login και session fixation.** Πριν πατήσετε «Σύνδεση», σημειώστε την τιμή του `JSESSIONID` (Application →
   Cookies). Συνδεθείτε ως `maria`: καταλήγετε στο `/students/new`, τη σελίδα που ζητήσατε στο βήμα 1 (`returnTo`),
   και το μενού γράφει «Συνδεδεμένος: **maria**». Ξανακοιτάξτε το `JSESSIONID`: είναι **διαφορετικό**. Στο Network,
   η απάντηση του POST `/login` έχει νέο `Set-Cookie`. Αυτό είναι το `changeSessionId()`.
6. **HttpOnly.** Στην καρτέλα **Console** γράψτε `document.cookie` και πατήστε Enter. Το `JSESSIONID` **δεν**
   εμφανίζεται, παρότι υπάρχει και στέλνεται σε κάθε request.
7. **Ένα session ανά browser.** Ανοίξτε την ίδια σελίδα σε ένα παράθυρο ανώνυμης περιήγησης: εκεί δεν είστε
   συνδεδεμένοι. Συνδεθείτε ως `nikos`: έχετε τώρα δύο χρήστες συνδεδεμένους ταυτόχρονα, έναν σε κάθε παράθυρο.
8. **Logout.** Πατήστε «Αποσύνδεση»: καταλήγετε στο login, και η λίστα φοιτητών σας ξαναστέλνει στο login. Γράψτε
   στη γραμμή διευθύνσεων <http://localhost:8080/studentlab/logout>: **405**, γιατί αυτό είναι GET.
9. **Timeout.** Βάλτε **προσωρινά** `<session-timeout>1</session-timeout>` στο `web.xml`, Run, συνδεθείτε, και μην
   κάνετε τίποτα για δύο λεπτά. Με το επόμενο κλικ καταλήγετε στο login: το session έληξε. Επαναφέρετε το `30`.

> **Το κουμπί «Πίσω» μετά το logout** μπορεί να δείξει ακόμα μια σελίδα της εφαρμογής. Δεν είναι κενό ασφαλείας: ο
> browser δείχνει ένα αντίγραφο από την **cache** του, χωρίς να ρωτήσει τον server. Με το πρώτο κλικ ή refresh το
> request φτάνει στο φίλτρο, και καταλήγετε στο login. Δείτε την [άσκηση 1](#ασκήσεις) για το πώς λέμε στον browser
> να μην κρατά αντίγραφα.

---

## 20. Επέκταση: ρόλοι και 403

Μέχρι εδώ η εφαρμογή ξέρει δύο καταστάσεις: «συνδεδεμένος» και «όχι». Αυτό είναι authentication. Συχνά όμως
χρειαζόμαστε και **authorization** ανάλογα με τον χρήστη: όλοι οι συνδεδεμένοι βλέπουν και επεξεργάζονται φοιτητές,
αλλά μόνο ο **διαχειριστής** διαγράφει φοιτητές και φτιάχνει μαθήματα. Γι' αυτό ο πίνακας `users` έχει ήδη τη στήλη
`role`.

| Ενέργεια                         | URL                 | Ποιος |
|----------------------------------|---------------------|-------|
| διαγραφή φοιτητή                 | `/students/delete`  | μόνο `ADMIN` |
| νέο μάθημα                       | `/courses/new`      | μόνο `ADMIN` |
| όλα τα υπόλοιπα                  |                     | κάθε συνδεδεμένος |

### 20.1 Ένας διαχειριστής

Διαχειριστή δεν γίνεται κανείς από τη φόρμα εγγραφής. Τον ορίζουμε στη βάση:

```sql
UPDATE users SET role = 'ADMIN' WHERE username = 'maria';
```

Αν η `maria` είναι ήδη συνδεδεμένη, **δεν** θα δει καμία διαφορά μέχρι να κάνει logout και login. Το session κρατά
ένα **αντίγραφο** του χρήστη, όπως ήταν τη στιγμή του login· η εφαρμογή δεν ξαναδιαβάζει τη βάση σε κάθε request.
Είναι το αντίτιμο του να κρατάμε τον χρήστη στο session (το ίδιο ισχύει και ανάποδα: αν αφαιρέσουμε τον ρόλο, ο
χρήστης τον κρατά μέχρι να λήξει το session του).

### 20.2 Το AdminFilter

Ένα δεύτερο φίλτρο, μόνο για τα URLs του διαχειριστή:

**Αρχείο:** `src/main/java/gr/uniwa/ice/studentlab/filter/AdminFilter.java`

```java
package gr.uniwa.ice.studentlab.filter;

import gr.uniwa.ice.studentlab.model.User;
import jakarta.servlet.FilterChain;
import jakarta.servlet.ServletException;
import jakarta.servlet.http.HttpFilter;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import jakarta.servlet.http.HttpSession;
import java.io.IOException;

// Authorization: μόνο ο ADMIN περνά. Τα URLs του δηλώνονται στο web.xml, ΜΕΤΑ το AuthenticationFilter.
public class AdminFilter extends HttpFilter {

    @Override
    protected void doFilter(HttpServletRequest request, HttpServletResponse response, FilterChain chain)
            throws IOException, ServletException {

        HttpSession session = request.getSession(false);
        User user = (session == null) ? null : (User) session.getAttribute("user");

        if (user != null && user.isAdmin()) {
            chain.doFilter(request, response);
        } else {
            // Ξέρουμε ποιος είναι (το AuthenticationFilter πέρασε), αλλά δεν έχει δικαίωμα: 403
            response.sendError(HttpServletResponse.SC_FORBIDDEN, "Η ενέργεια επιτρέπεται μόνο σε διαχειριστές.");
        }
    }
}
```

Εδώ **δεν** κάνουμε redirect στο login: ο χρήστης **είναι** συνδεδεμένος, και ένα νέο login δεν θα άλλαζε τίποτα.
Του απαντάμε **403 Forbidden** (ενότητα 6).

### 20.3 Η σειρά των φίλτρων: από τα annotations στο web.xml

Τώρα ένα request στο `/students/delete` περνά από **δύο** φίλτρα, και η **σειρά** μετράει: πρώτα «είσαι
συνδεδεμένος;» (αλλιώς login), και μετά «είσαι διαχειριστής;» (αλλιώς 403). Με ανάποδη σειρά, ένας επισκέπτης χωρίς
login θα έπαιρνε 403 αντί να σταλεί στο login.

Με annotations (`@WebFilter`) **δεν** μπορούμε να ορίσουμε τη σειρά: η προδιαγραφή των Servlets λέει ότι είναι
απροσδιόριστη. Τη σειρά την ορίζει μόνο το `web.xml`: τα φίλτρα εκτελούνται με τη σειρά που εμφανίζονται τα
`<filter-mapping>`. Οπότε:

1. **Σβήστε** το `@WebFilter("/*")` (και το `import` του) από το `AuthenticationFilter`. Αν μείνει, ο Tomcat θα
   φτιάξει **δύο** φίλτρα από την ίδια κλάση (ένα από το annotation, ένα από το `web.xml`), και ο έλεγχος θα γίνεται
   δύο φορές.
2. Δηλώστε και τα δύο φίλτρα στο `web.xml`, μετά το `<session-config>`:

**Αρχείο:** `src/main/webapp/WEB-INF/web.xml`

```xml
  <!-- Φίλτρα. Η σειρά των <filter-mapping> είναι η σειρά της αλυσίδας. -->
  <filter>
    <filter-name>AuthenticationFilter</filter-name>
    <filter-class>gr.uniwa.ice.studentlab.filter.AuthenticationFilter</filter-class>
  </filter>
  <filter>
    <filter-name>AdminFilter</filter-name>
    <filter-class>gr.uniwa.ice.studentlab.filter.AdminFilter</filter-class>
  </filter>

  <!-- 1ο: είσαι συνδεδεμένος; -->
  <filter-mapping>
    <filter-name>AuthenticationFilter</filter-name>
    <url-pattern>/*</url-pattern>
  </filter-mapping>
  <!-- 2ο: είσαι διαχειριστής; Μόνο για αυτά τα URLs. -->
  <filter-mapping>
    <filter-name>AdminFilter</filter-name>
    <url-pattern>/students/delete</url-pattern>
    <url-pattern>/courses/new</url-pattern>
  </filter-mapping>
```

- **`<filter>`**: δίνει ένα όνομα σε μια κλάση φίλτρου, όπως το `<servlet>` για τα servlets.
- **`<filter-mapping>`**: σε ποια URLs εφαρμόζεται το φίλτρο με αυτό το όνομα. Ένα mapping μπορεί να έχει πολλά
  `<url-pattern>`.

```mermaid
flowchart LR
    B["POST /students/delete"] --> A["AuthenticationFilter<br/>(/*)"]
    A -->|"χωρίς user"| L["302 → /login"]
    A -->|"με user"| D["AdminFilter<br/>(/students/delete, /courses/new)"]
    D -->|"όχι ADMIN"| E["403"]
    D -->|"ADMIN"| C["StudentDeleteController"]
```

Για το `/students` (λίστα) εφαρμόζεται μόνο το πρώτο φίλτρο, γιατί το δεύτερο δεν ταιριάζει.

### 20.4 Τα κουμπιά που δεν χρειάζονται

Ένας απλός χρήστης βλέπει ακόμα το κουμπί «Διαγραφή» και το link «Νέο μάθημα», και αν τα πατήσει παίρνει 403. Είναι
πιο φιλικό να μην τα βλέπει καθόλου. Στο `header.jspf`, το link «Νέο μάθημα» μπαίνει σε ένα `<c:if>`, και δίπλα στο
όνομα γράφουμε αν ο χρήστης είναι διαχειριστής:

**Αρχείο:** `src/main/webapp/WEB-INF/views/header.jspf`

```jsp
        <a href="${ctx}/courses">Μαθήματα</a>
        <c:if test="${sessionScope.user.admin}">
            | <a href="${ctx}/courses/new">Νέο μάθημα</a>
        </c:if>
        <c:choose>
            <c:when test="${not empty sessionScope.user}">
                | Συνδεδεμένος: <strong><c:out value="${sessionScope.user.username}"/></strong>
                <c:if test="${sessionScope.user.admin}">(διαχειριστής)</c:if>
```

Το ίδιο στη `student-view.jsp`, γύρω από τη φόρμα της διαγραφής:

**Αρχείο:** `src/main/webapp/WEB-INF/views/student-view.jsp`

```jsp
        <c:if test="${sessionScope.user.admin}">
            <form method="post" action="${pageContext.request.contextPath}/students/delete"
                  style="display: inline"
                  onsubmit="return confirm('Να διαγραφεί ο φοιτητής;');">
                <input type="hidden" name="am" value="${student.am}">
                <button type="submit">Διαγραφή</button>
            </form>
        </c:if>
```

και στη `course-list.jsp`, γύρω από το link «Νέο μάθημα» στο κάτω μέρος:

**Αρχείο:** `src/main/webapp/WEB-INF/views/course-list.jsp`

```jsp
    <c:if test="${sessionScope.user.admin}">
        <p><a href="${pageContext.request.contextPath}/courses/new">Νέο μάθημα</a></p>
    </c:if>
```

Το `${sessionScope.user.admin}` καλεί την `isAdmin()` της `User`. Αν δεν υπάρχει χρήστης, το EL δεν πετά
`NullPointerException`: το αποτέλεσμα είναι απλώς `false`.

> **Το να κρύψουμε ένα κουμπί ΔΕΝ είναι ασφάλεια.** Ο browser είναι του χρήστη: με F12 μπορεί να ξαναφτιάξει τη
> φόρμα της διαγραφής, ή να στείλει το POST με το `curl`. Ό,τι κάναμε στις JSP είναι μόνο για να μη βλέπει ο χρήστης
> κουμπιά που δεν δουλεύουν. Την **ασφάλεια** την κάνει το `AdminFilter`, στον server. Ο κανόνας: **κάθε έλεγχος
> δικαιωμάτων γίνεται στον server**· ο έλεγχος στη σελίδα είναι μόνο ευκολία.

### 20.5 Δοκιμή

1. **Clean and Build** και **Run**. Συνδεθείτε ως `nikos` (απλός χρήστης): δεν υπάρχει «Νέο μάθημα» στο μενού ούτε
   «Διαγραφή» στη σελίδα ενός φοιτητή.
2. Γράψτε στη γραμμή διευθύνσεων <http://localhost:8080/studentlab/courses/new>: **403**, με τη σελίδα λάθους του
   Tomcat (θα τη φτιάξουμε στην [ενότητα 21](#21-επέκταση-μία-σελίδα-λάθους)).
3. Δοκιμάστε και τη διαγραφή «με το χέρι». Στην Console των Developer Tools, ενώ είστε στη σελίδα της εφαρμογής:

   ```javascript
   fetch('/studentlab/students/delete', {
       method: 'POST',
       headers: {'Content-Type': 'application/x-www-form-urlencoded'},
       body: 'am=21390002'
   }).then(r => console.log(r.status));
   ```

   Τυπώνει `403`, και ο φοιτητής **δεν** διαγράφεται. Το κουμπί έλειπε, αλλά δεν είναι αυτό που μας προστατεύει.
4. Logout, login ως `maria` (μετά το `UPDATE` του 20.1): «(διαχειριστής)» στο μενού, «Νέο μάθημα», «Διαγραφή», και
   όλα δουλεύουν.

---

## 21. Επέκταση: μία σελίδα λάθους

Το 403 του προηγούμενου βήματος, όπως και κάθε 404 (π.χ. `/students/999`) ή 500, εμφανίζεται με την **προεπιλεγμένη**
σελίδα του Tomcat: στα αγγλικά, χωρίς μενού, και στο 500 με όλο το stack trace της Java. Το stack trace βοηθά εμάς
στην ανάπτυξη, αλλά σε μια πραγματική εφαρμογή **δεν** το δείχνουμε σε κανέναν: λέει σε έναν επιτιθέμενο ποιες
κλάσεις, βιβλιοθήκες και εκδόσεις χρησιμοποιούμε.

Με το `<error-page>` του `web.xml` λέμε στον Tomcat ποια σελίδα να δείχνει για κάθε κωδικό. Αντί για μία JSP ανά
κωδικό, φτιάχνουμε **μία** για όλους:

**Αρχείο:** `src/main/webapp/WEB-INF/web.xml` (μετά τα φίλτρα)

```xml
  <!-- Μία σελίδα λάθους για όλα -->
  <error-page>
    <error-code>403</error-code>
    <location>/WEB-INF/views/error.jsp</location>
  </error-page>
  <error-page>
    <error-code>404</error-code>
    <location>/WEB-INF/views/error.jsp</location>
  </error-page>
  <error-page>
    <error-code>500</error-code>
    <location>/WEB-INF/views/error.jsp</location>
  </error-page>
```

**Αρχείο:** `src/main/webapp/WEB-INF/views/error.jsp`

```jsp
<%@ page contentType="text/html; charset=UTF-8" pageEncoding="UTF-8" isErrorPage="true" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<%-- Ο Tomcat βάζει τα στοιχεία του λάθους σε request attributes με αυτά τα ονόματα --%>
<c:set var="status" value="${requestScope['jakarta.servlet.error.status_code']}"/>
<c:set var="message" value="${requestScope['jakarta.servlet.error.message']}"/>
<c:set var="pageTitle" value="Σφάλμα ${status}"/>
<%@ include file="/WEB-INF/views/header.jspf" %>
    <h1>Σφάλμα <c:out value="${status}"/></h1>

    <c:choose>
        <c:when test="${status == 403}"><p>Δεν έχετε δικαίωμα για αυτή την ενέργεια.</p></c:when>
        <c:when test="${status == 404}"><p>Η σελίδα δεν βρέθηκε.</p></c:when>
        <c:otherwise><p>Κάτι πήγε στραβά. Δοκιμάστε ξανά σε λίγο.</p></c:otherwise>
    </c:choose>

    <%-- Το μήνυμα του sendError(..., "μήνυμα"). Στο 500 όχι: θα ήταν το μήνυμα ενός exception. --%>
    <c:if test="${not empty message and status != 500}">
        <p><c:out value="${message}"/></p>
    </c:if>

    <p><a href="${ctx}/students">Πίσω στους φοιτητές</a></p>
<%@ include file="/WEB-INF/views/footer.jspf" %>
```

- **Πώς φτάνει εδώ ο Tomcat:** όταν ένας controller ή φίλτρο καλεί `response.sendError(403, "...")`, ή όταν ένας
  controller πετά exception (500), ο Tomcat κάνει ένα εσωτερικό forward στη σελίδα του `<location>`. Γι' αυτό η
  σελίδα μπορεί να είναι μέσα στο `WEB-INF`: ο browser δεν την ανοίγει ποτέ απευθείας. Η γραμμή διευθύνσεων δείχνει
  το αρχικό URL, και ο κωδικός της απάντησης μένει 403 / 404 / 500.
- **`jakarta.servlet.error.status_code`** και **`jakarta.servlet.error.message`**: ο Tomcat, πριν από το forward,
  βάζει τα στοιχεία του λάθους στο request με αυτά τα ονόματα. Επειδή περιέχουν τελείες, στο EL τα γράφουμε με
  αγκύλες: `${requestScope['...']}`. Το μήνυμα είναι το δεύτερο όρισμα του `sendError`, π.χ. «Δεν βρέθηκε ο
  φοιτητής.» των controllers του lab-form. Στο 500 **δεν** το δείχνουμε: εκεί είναι το μήνυμα του exception, που
  μπορεί να περιέχει εσωτερικές λεπτομέρειες (ονόματα πινάκων, SQL).
- **`isErrorPage="true"`**: δίνει στη σελίδα πρόσβαση στο exception που προκάλεσε ένα 500, με
  `${pageContext.exception}`. Εμείς δεν το εμφανίζουμε, για τον λόγο που είπαμε· το stack trace είναι πάντα στο
  Output του NetBeans. (Στο παλιό υλικό θα δείτε `${exception.message}`: στο EL **δεν** υπάρχει μεταβλητή
  `exception`, οπότε αυτό βγάζει πάντα κενό.)
- Η σελίδα έχει το κοινό μενού, οπότε ο χρήστης μπορεί να συνεχίσει από εκεί που ήταν.

**Δοκιμή:** **Run**, και:

| Τι κάνετε | Τι βλέπετε |
|-----------|------------|
| ως `nikos`, <http://localhost:8080/studentlab/courses/new> | «Σφάλμα 403», «Η ενέργεια επιτρέπεται μόνο σε διαχειριστές.» |
| <http://localhost:8080/studentlab/students/999> | «Σφάλμα 404», «Δεν βρέθηκε ο φοιτητής.» |
| σταματήστε τη MySQL και ανοίξτε τη λίστα φοιτητών | «Σφάλμα 500», «Κάτι πήγε στραβά», χωρίς stack trace. Το stack trace είναι στο Output. |

---

## 22. Επέκταση: παρακολούθηση του session

Όλα όσα είπαμε στις ενότητες 1–7 γίνονται «αόρατα», μέσα στον Tomcat. Σε αυτό το βήμα φτιάχνουμε δύο εργαλεία για να
τα **δούμε**: έναν **listener** που γράφει στο Output κάθε φορά που κάτι συμβαίνει σε ένα session, και μια σελίδα
`/session` που δείχνει το session μας.

### 22.1 Ο SessionListener

Ένας **listener** είναι μια κλάση που ο Tomcat ειδοποιεί όταν συμβαίνει ένα **γεγονός** (event). Δεν τον καλούμε
εμείς: τον καλεί ο ίδιος ο Tomcat. Για τα sessions υπάρχουν τρία interfaces:

| Interface | Μέθοδοι | Πότε καλούνται |
|-----------|---------|----------------|
| `HttpSessionListener` | `sessionCreated`, `sessionDestroyed` | νέο session / τέλος του (invalidate ή timeout) |
| `HttpSessionIdListener` | `sessionIdChanged` | αλλαγή ID, δηλαδή το `changeSessionId()` του login |
| `HttpSessionAttributeListener` | `attributeAdded`, `attributeReplaced`, `attributeRemoved` | `setAttribute` / `removeAttribute` σε οποιοδήποτε session |

Νέο package `listener`:

**Αρχείο:** `src/main/java/gr/uniwa/ice/studentlab/listener/SessionListener.java`

```java
package gr.uniwa.ice.studentlab.listener;

import jakarta.servlet.annotation.WebListener;
import jakarta.servlet.http.HttpSessionAttributeListener;
import jakarta.servlet.http.HttpSessionBindingEvent;
import jakarta.servlet.http.HttpSessionEvent;
import jakarta.servlet.http.HttpSessionIdListener;
import jakarta.servlet.http.HttpSessionListener;
import java.time.LocalTime;
import java.time.format.DateTimeFormatter;

// Ο Tomcat καλεί αυτές τις μεθόδους μόνος του, όταν συμβαίνει κάτι σε ένα session.
// Γράφουν στο Output του NetBeans (καρτέλα του Tomcat).
@WebListener
public class SessionListener
        implements HttpSessionListener, HttpSessionIdListener, HttpSessionAttributeListener {

    private static final DateTimeFormatter TIME = DateTimeFormatter.ofPattern("HH:mm:ss");

    private void log(String message) {
        System.out.println("[session " + LocalTime.now().format(TIME) + "] " + message);
    }

    // HttpSessionListener: δημιουργία και τέλος (invalidate ή timeout)
    @Override
    public void sessionCreated(HttpSessionEvent e) {
        log("ΝΕΟ        " + e.getSession().getId());
    }

    @Override
    public void sessionDestroyed(HttpSessionEvent e) {
        log("ΤΕΛΟΣ      " + e.getSession().getId());
    }

    // HttpSessionIdListener: αλλαγή ID (το changeSessionId() του login)
    @Override
    public void sessionIdChanged(HttpSessionEvent e, String oldSessionId) {
        log("ΝΕΟ ID     " + oldSessionId + " → " + e.getSession().getId());
    }

    // HttpSessionAttributeListener: setAttribute / removeAttribute
    @Override
    public void attributeAdded(HttpSessionBindingEvent e) {
        log("+ " + e.getName() + "   στο " + e.getSession().getId());
    }

    @Override
    public void attributeReplaced(HttpSessionBindingEvent e) {
        log("~ " + e.getName() + "   στο " + e.getSession().getId());
    }

    @Override
    public void attributeRemoved(HttpSessionBindingEvent e) {
        log("- " + e.getName() + "   από " + e.getSession().getId());
    }
}
```

- **`@WebListener`**: όπως τα `@WebServlet` και `@WebFilter`. Ο Tomcat βρίσκει την κλάση όταν ξεκινά η εφαρμογή,
  βλέπει ποια interfaces υλοποιεί, και την καλεί για τα αντίστοιχα γεγονότα. (Εναλλακτικά: `<listener>` στο
  `web.xml`.)
- **`DateTimeFormatter`** και όχι `SimpleDateFormat`: ο listener είναι **ένα** αντικείμενο που καλείται από πολλά
  threads ταυτόχρονα, ένα για κάθε request. Το `SimpleDateFormat` του παλιού υλικού δεν είναι thread‑safe, και ως
  κοινό πεδίο μπορεί να τυπώσει λάθος ημερομηνίες. Το `DateTimeFormatter` είναι.

Με τον listener, μια πλήρης «ζωή» στο Output του NetBeans μοιάζει έτσι:

```
[session 09:04:55] ΝΕΟ        2C6A4679EB0E4CF2A2D9227306386C14          ← η login.jsp φτιάχνει session
[session 09:04:56] ΝΕΟ ID     2C6A4679EB0E... → 46D88F21A40BC846B7...   ← changeSessionId() στο login
[session 09:04:56] + user   στο 46D88F21A40BC846B7EBD3D85B39915B        ← setAttribute("user", ...)
[session 09:05:30] ΤΕΛΟΣ      46D88F21A40BC846B7EBD3D85B39915B          ← logout: invalidate()
[session 09:05:30] - user   από 46D88F21A40BC846B7EBD3D85B39915B        ← ...που σβήνει και τα attributes
```

Αν πρώτα πήγατε σε μια προστατευμένη σελίδα, θα δείτε και ένα `+ returnTo` από το φίλτρο, και το `- returnTo` του
login.

### 22.2 Η σελίδα /session

**Αρχείο:** `src/main/java/gr/uniwa/ice/studentlab/controller/SessionInfoController.java`

```java
package gr.uniwa.ice.studentlab.controller;

import jakarta.servlet.ServletException;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.HttpServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import jakarta.servlet.http.HttpSession;
import java.io.IOException;
import java.time.Instant;
import java.time.ZoneId;
import java.time.format.DateTimeFormatter;

// GET /session → τι ξέρει ο server για το session μας (σελίδα για πειράματα)
@WebServlet("/session")
public class SessionInfoController extends HttpServlet {

    @Override
    protected void doGet(HttpServletRequest request, HttpServletResponse response)
            throws ServletException, IOException {

        HttpSession session = request.getSession(false);   // εδώ υπάρχει πάντα: το φίλτρο το εξασφαλίζει
        request.setAttribute("sessionId", session.getId());
        request.setAttribute("created", time(session.getCreationTime()));
        request.setAttribute("lastAccessed", time(session.getLastAccessedTime()));
        request.setAttribute("maxInactive", session.getMaxInactiveInterval());
        request.setAttribute("isNew", session.isNew());
        request.getRequestDispatcher("/WEB-INF/views/session-info.jsp").forward(request, response);
    }

    // ms από το 1970 → "09:04:13"
    private String time(long millis) {
        return Instant.ofEpochMilli(millis).atZone(ZoneId.systemDefault())
                .format(DateTimeFormatter.ofPattern("HH:mm:ss"));
    }
}
```

**Αρχείο:** `src/main/webapp/WEB-INF/views/session-info.jsp`

```jsp
<%@ page contentType="text/html; charset=UTF-8" pageEncoding="UTF-8" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<c:set var="pageTitle" value="Το session μου"/>
<%@ include file="/WEB-INF/views/header.jspf" %>
    <h1>Το session μου</h1>

    <h2>Στοιχεία</h2>
    <table border="1">
        <tr><th>ID</th><td><c:out value="${sessionId}"/></td></tr>
        <tr><th>Δημιουργήθηκε</th><td>${created}</td></tr>
        <tr><th>Τελευταίο request</th><td>${lastAccessed}</td></tr>
        <tr><th>Λήγει μετά από</th><td>${maxInactive} δευτερόλεπτα αδράνειας</td></tr>
        <tr><th>isNew()</th><td>${isNew}</td></tr>
    </table>

    <h2>Attributes του session</h2>
    <table border="1">
        <c:forEach var="a" items="${sessionScope}">
            <tr><th><c:out value="${a.key}"/></th><td><c:out value="${a.value}"/></td></tr>
        </c:forEach>
    </table>

    <h2>Cookies που έστειλε ο browser</h2>
    <table border="1">
        <c:forEach var="c" items="${cookie}">
            <tr><th><c:out value="${c.key}"/></th><td><c:out value="${c.value.value}"/></td></tr>
        </c:forEach>
    </table>
<%@ include file="/WEB-INF/views/footer.jspf" %>
```

- **`${sessionScope}`** και **`${cookie}`** είναι `Map`. Το `<c:forEach>` πάνω σε ένα `Map` δίνει ένα ζευγάρι κάθε
  φορά, με `.key` και `.value`. Στο `${cookie}` το `.value` είναι ολόκληρο το αντικείμενο `Cookie`, γι' αυτό
  γράφουμε `.value.value`.
- Στα attributes, ο χρήστης εμφανίζεται ως `maria (ADMIN)`: αυτό είναι το `toString()` της `User` (χωρίς το hash).

Και ένα link στο μενού, πριν από το «Συνδεδεμένος»:

**Αρχείο:** `src/main/webapp/WEB-INF/views/header.jspf`

```jsp
            <c:when test="${not empty sessionScope.user}">
                | <a href="${ctx}/session">Το session μου</a>
                | Συνδεδεμένος: <strong><c:out value="${sessionScope.user.username}"/></strong>
```

### 22.3 Δοκιμή

1. **Run**, ανοίξτε το **Output** (καρτέλα του Tomcat), και κάντε login. Δείτε τις γραμμές `ΝΕΟ ID` και `+ user`.
2. Ανοίξτε «Το session μου». Το ID του πίνακα είναι **ίδιο** με την τιμή του cookie `JSESSIONID` στον πίνακα από
   κάτω και στα Developer Tools: αυτή είναι η σύνδεση cookie και session της ενότητας 3.1.
3. Κάντε refresh: το «Τελευταίο request» αλλάζει, το «Δημιουργήθηκε» όχι. Το `isNew()` είναι `false`, γιατί ο browser
   έχει ήδη στείλει πίσω το cookie.
4. Αποσυνδεθείτε και δείτε το `ΤΕΛΟΣ` στο Output.
5. Με `<session-timeout>1</session-timeout>`, συνδεθείτε και περιμένετε: σε λίγα λεπτά εμφανίζεται μόνο του το
   `ΤΕΛΟΣ`, **χωρίς** κανένα request. Ο Tomcat ελέγχει περίπου κάθε λεπτό για sessions που έληξαν, οπότε το
   `ΤΕΛΟΣ` εμφανίζεται λίγο μετά τη λήξη, όχι ακριβώς στο ένα λεπτό.

> **Ο κώδικας μέχρι εδώ:** το project όπως είναι στο τέλος της ενότητας 22, με όλες τις επεκτάσεις (ρόλοι, σελίδα
> λάθους, listener), είναι στο **[studentlab-auth.zip](studentlab-auth.zip)**. Χρειάζεται τη βάση του lab-db και τον
> πίνακα `users` της [ενότητας 11](#11-ο-πίνακας-users).

---

## Συχνά προβλήματα

| Πρόβλημα | Αιτία / Λύση |
|----------|--------------|
| Ο browser λέει **«too many redirects»** (`ERR_TOO_MANY_REDIRECTS`) | Το φίλτρο στέλνει το `/login` στο `/login`. Λείπει το `"/login"` από το `PUBLIC_PATHS`, ή είναι γραμμένο αλλιώς (π.χ. `"login"` χωρίς `/`). |
| Η σελίδα login εμφανίζεται χωρίς CSS / εικόνες | Αν προσθέσετε αρχεία όπως `css/style.css`, και αυτά περνούν από το φίλτρο `/*`. Προσθέστε έναν έλεγχο π.χ. `path.startsWith("/css/")` στο φίλτρο. |
| Μετά το login το μενού δεν δείχνει τον χρήστη, ή το φίλτρο ξαναστέλνει στο login | Το όνομα του attribute διαφέρει: `setAttribute("User", ...)` στο login και `getAttribute("user")` στο φίλτρο. Τα ονόματα είναι case‑sensitive. |
| `IllegalStateException` στο `changeSessionId()` | Καλείται χωρίς να υπάρχει session. Καλέστε πρώτα `request.getSession()` (16.1). |
| `Data truncation: Data too long for column 'password_hash'` | Η στήλη είναι μικρότερη από το hash (π.χ. `VARCHAR(50)`). Πρέπει `VARCHAR(255)` (ενότητα 11). |
| «Λάθος username ή κωδικός» με σωστά στοιχεία | Ο χρήστης φτιάχτηκε με άλλον τρόπο (π.χ. `INSERT` με `SHA2(...)` από το παλιό υλικό). Η `verify()` καταλαβαίνει μόνο hashes του bcrypt (`$2a$...`). Σβήστε τον και φτιάξτε τον από τη φόρμα εγγραφής. |
| Το login αργεί περίπου ένα τέταρτο του δευτερολέπτου | Σκόπιμο: το cost 12 του bcrypt (ενότητα 13). |
| `ClassNotFoundException` / `NoClassDefFoundError: org/mindrot/jbcrypt/BCrypt` | Λείπει η dependency `jbcrypt` από το `pom.xml`, ή έχει `<scope>provided</scope>`, ή δεν έγινε Build μετά την αλλαγή του `pom.xml` (13). |
| **405** στην «Αποσύνδεση» | Η φόρμα του `header.jspf` δεν έχει `method="post"`, ή γράψατε το logout ως `<a href>`. |
| Η φόρμα δίνει **405** στο `/login` ή στο `/register` | Λείπει η `doPost` ή η `doGet` από τον controller, ή η υπογραφή της είναι λάθος (π.χ. `doPost(HttpServletRequest req)` χωρίς response). Βάλτε `@Override` για να το πιάνει ο compiler. |
| Μετά από κάθε **Run** πρέπει να ξανακάνω login | Φυσιολογικό: τα sessions είναι μόνο στη μνήμη, και η αλλαγή σε κλάση Java κάνει reload την εφαρμογή (3.4). |
| Ο διαχειριστής δεν βλέπει τα κουμπιά μετά το `UPDATE ... role = 'ADMIN'` | Το session κρατά τον χρήστη όπως ήταν στο login. Logout και login (20.1). |
| Ως απλός χρήστης παίρνω 403 **παντού** | Το `AdminFilter` έχει mapping `/*`. Πρέπει μόνο τα URLs του διαχειριστή (20.3). |
| Το φίλτρο τρέχει **δύο** φορές (διπλές γραμμές στο Output) | Το `AuthenticationFilter` έχει ακόμα `@WebFilter` **και** δήλωση στο `web.xml` (20.3). Σβήστε το annotation. |
| Χωρίς login παίρνω 403 αντί για redirect στο login | Λάθος σειρά των `<filter-mapping>` στο `web.xml`: το `AdminFilter` είναι πριν από το `AuthenticationFilter`. |
| Η σελίδα λάθους δείχνει «Σφάλμα» χωρίς κωδικό | Το όνομα του attribute είναι λάθος. Από τον Tomcat 10 είναι `jakarta.servlet.error.status_code` (όχι `javax.`...). |
| Δεν βλέπω το cookie `JSESSIONID` στο `document.cookie` | Σωστά: είναι `HttpOnly` (ενότητα 2.1). Φαίνεται στο Application → Cookies. |
| Σε άλλο browser / ανώνυμο παράθυρο δεν είμαι συνδεδεμένος | Σωστά: κάθε browser έχει το δικό του cookie, άρα το δικό του session (3.1). |

---

## Ασκήσεις

1. **Όχι αντίγραφα στην cache.** Μετά το logout, το «Πίσω» του browser δείχνει ακόμα σελίδες της εφαρμογής (19). Στο
   `AuthenticationFilter`, πριν από το `chain.doFilter(...)` για συνδεδεμένο χρήστη, προσθέστε
   `response.setHeader("Cache-Control", "no-store");`. Τι αλλάζει στο «Πίσω» μετά το logout; Γιατί δεν το βάζουμε
   και στις δημόσιες σελίδες;
2. **Αλλαγή κωδικού.** Φτιάξτε μια σελίδα `/account/password` με τρία πεδία: τρέχων κωδικός, νέος, νέος ξανά. Ο
   controller ελέγχει τον τρέχοντα με `verify()`, και αν είναι σωστός αποθηκεύει το `hash()` του νέου με μια
   `updatePassword(int id, String hash)` στο `UserRepository`. Γιατί ζητάμε τον **τρέχοντα** κωδικό, αφού ο χρήστης
   είναι ήδη συνδεδεμένος; (Υπόδειξη: ποιος άλλος μπορεί να κάθεται μπροστά σε έναν ανοιχτό browser;)
3. **Μήνυμα μετά το redirect (flash message).** Μετά την καταχώρηση ενός φοιτητή, ο `StudentFormController` κάνει
   redirect στη λίστα. Θέλουμε η λίστα να δείχνει **μία φορά** «Ο φοιτητής αποθηκεύτηκε.». Ένα request attribute
   δεν επιβιώνει από το redirect (ενότητα 4). Βάλτε το μήνυμα στο session πριν από το redirect, και στη λίστα
   εμφανίστε το και **σβήστε** το (`<c:remove var="flash" scope="session"/>`). Τι θα γινόταν αν δεν το σβήνατε;
4. **Χρόνος απόκρισης και user enumeration.** Το μήνυμα του login είναι ίδιο, αλλά ο **χρόνος** όχι: όταν ο χρήστης
   δεν υπάρχει, η `verify()` (ένα τέταρτο του δευτερολέπτου) δεν εκτελείται καθόλου. Μετρήστε το:

   ```bash
   curl -s -o /dev/null -w '%{time_total}\n' -d 'username=maria&password=x' http://localhost:8080/studentlab/login
   curl -s -o /dev/null -w '%{time_total}\n' -d 'username=xxxxx&password=x' http://localhost:8080/studentlab/login
   ```

   Διορθώστε το: όταν ο χρήστης δεν υπάρχει, καλέστε την `verify()` με ένα σταθερό «ψεύτικο» hash (φτιαγμένο μία
   φορά με `PasswordHasher.hash(...)`), ώστε οι δύο περιπτώσεις να διαρκούν το ίδιο.
5. **Πόσοι είναι συνδεδεμένοι;** Στον `SessionListener`, κρατήστε ένα πεδίο `AtomicInteger` που αυξάνεται στο
   `sessionCreated` και μειώνεται στο `sessionDestroyed`, και αποθηκεύστε την τιμή του στο **application scope**
   (`e.getSession().getServletContext().setAttribute("activeSessions", ...)`). Εμφανίστε την στη σελίδα `/session`.
   Γιατί `AtomicInteger` και όχι `int`; Γιατί ο αριθμός είναι συνήθως **μεγαλύτερος** από τους χρήστες που έχουν
   κάνει login (υπόδειξη: 3.2);
6. **Κλείδωμα μετά από αποτυχίες.** Μετά από 5 λάθος κωδικούς για το ίδιο username, το login να απορρίπτεται για 1
   λεπτό, ακόμα και με σωστό κωδικό. Πού θα κρατήσετε τις αποτυχίες; Γιατί **όχι** στο session του browser που
   δοκιμάζει; (Υπόδειξη: τι κάνει ένας επιτιθέμενος αν απλώς δεν στείλει το cookie;) Δοκιμάστε με ένα
   `ConcurrentHashMap<String, Integer>` στο application scope.
7. **Ο φοιτητής βλέπει μόνο τον εαυτό του.** Προσθέστε στον πίνακα `users` μια στήλη `student_am INT NULL` με
   `FOREIGN KEY` στον `students`, και έναν τρίτο ρόλο `STUDENT` (θυμηθείτε το `CHECK`). Ένας χρήστης με ρόλο
   `STUDENT` να μπορεί να ανοίξει **μόνο** τη δική του σελίδα, `/students/{το am του}`, και για κάθε άλλον φοιτητή να
   παίρνει 403. Μπορεί αυτός ο έλεγχος να γίνει με ένα φίλτρο και ένα `<url-pattern>`, όπως στο 20.3; Γιατί όχι, και
   πού πρέπει να γίνει;
8. **CSRF token.** Το `SameSite=Lax` είναι η πρώτη άμυνα απέναντι στο CSRF (ενότητα 7). Η κλασική δεύτερη είναι ένα
   **token**: στο login, βάλτε στο session μια τυχαία τιμή (`csrfToken`, π.χ. 32 bytes από `SecureRandom` σε
   Base64). Κάθε φόρμα POST στέλνει την τιμή σε ένα `<input type="hidden" name="csrf" value="${sessionScope.csrfToken}">`.
   Ένα νέο φίλτρο απορρίπτει με 403 κάθε POST όπου το `csrf` δεν είναι ίδιο με αυτό του session. Γιατί μια κακόβουλη
   σελίδα σε άλλο site δεν μπορεί να ξέρει το token;
9. **Αύξηση του cost χωρίς να το καταλάβουν οι χρήστες (rehash στο login).** Αλλάξτε το `COST` της `PasswordHasher`
   από 12 σε 13. Οι νέοι χρήστες παίρνουν `$2a$13$...`, αλλά οι παλιοί μένουν στο `$2a$12$...` μέχρι να αλλάξουν
   κωδικό (13). Η συνηθισμένη λύση: **στο login**, αμέσως μετά από ένα **σωστό** `verify()`, αν το αποθηκευμένο hash
   έχει μικρότερο cost από το `COST`, ξαναφτιάξτε το με `hash()` και αποθηκεύστε το (`updatePassword` στο
   `UserRepository`, όπως στην άσκηση 2).
   - Γράψτε μια `static boolean needsRehash(String stored)` στην `PasswordHasher`. Το cost είναι οι δύο χαρακτήρες
     μετά το δεύτερο `$`: `Integer.parseInt(stored.substring(4, 6))`.
   - Γιατί η αναβάθμιση μπορεί να γίνει **μόνο** τη στιγμή του login, και όχι με ένα `UPDATE` σε όλους τους χρήστες
     μαζί;
   - Ελέγξτε με `SELECT username, LEFT(password_hash, 7) FROM users;` ότι μετά από ένα login ο παλιός χρήστης έχει
     πλέον `$2a$13$`.
