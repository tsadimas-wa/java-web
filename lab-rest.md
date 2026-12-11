# Lab: REST web services

Οδηγός εργαστηρίου, βήμα‑βήμα. Μέχρι τώρα οι εφαρμογές μας απαντούσαν με **HTML**: σελίδες φτιαγμένες για να τις
διαβάσει ένας **άνθρωπος** σε έναν browser. Εδώ φτιάχνουμε εφαρμογές που απαντούν με **δεδομένα** (JSON), φτιαγμένα
για να τα διαβάσει ένα **άλλο πρόγραμμα**: μια σελίδα με JavaScript, μια εφαρμογή κινητού, ή μια άλλη εφαρμογή Java.
Αυτά λέγονται **web services**, και ο πιο διαδεδομένος τρόπος να τα σχεδιάζουμε λέγεται **REST**.

Ξεκινάμε από τις βασικές έννοιες: τι είναι ένα web service, τι σημαίνει REST, πώς χρησιμοποιούμε τις μεθόδους, τους
κωδικούς και τους headers του HTTP, και πώς τα υλοποιεί η Java με το **Jakarta REST** (JAX‑RS) και το **Jersey**.

Μετά τα εφαρμόζουμε σε δύο μέρη:

- **[Μέρος Α](#μέρος-α-το-rest-api-μιας-βιβλιοθήκης):** ένα **νέο** project, η **library**: το REST API του
  δανεισμού βιβλίων μιας βιβλιοθήκης, με τη δική του βάση. Βιβλία, δανεισμοί, επιστροφές, κανόνες (διαθέσιμα
  αντίτυπα, όριο βιβλίων ανά φοιτητή), και λάθη σε JSON με τους σωστούς κωδικούς.
- **[Μέρος Β](#μέρος-β-το-studentlab-καλεί-τη-βιβλιοθήκη):** το **studentlab**, όπως το αφήσαμε στο τέλος του
  [lab-sessions-auth](lab-sessions-auth.md), γίνεται **πελάτης** της library. Η σελίδα κάθε φοιτητή δείχνει τα βιβλία
  που έχει δανειστεί, και από εκεί γίνεται δανεισμός και επιστροφή. Μερικές κλήσεις τις κάνει ο **server** (Java,
  `HttpClient`), και μία ο **browser** (JavaScript, `fetch`).
- **Επεκτάσεις:** προστασία των αλλαγών με **API key**, και **CORS**.

## Περιεχόμενα

- [1. Από τις σελίδες στα δεδομένα](#1-από-τις-σελίδες-στα-δεδομένα)
- [2. Τι είναι το REST](#2-τι-είναι-το-rest)
- [3. JSON](#3-json)
- [4. Οι μέθοδοι του HTTP](#4-οι-μέθοδοι-του-http)
- [5. Οι κωδικοί απάντησης σε ένα API](#5-οι-κωδικοί-απάντησης-σε-ένα-api)
- [6. Headers: τι στέλνω, τι δέχομαι](#6-headers-τι-στέλνω-τι-δέχομαι)
- [7. Σχεδιασμός των URLs](#7-σχεδιασμός-των-urls)
- [8. Web services στη Java: Jakarta REST και Jersey](#8-web-services-στη-java-jakarta-rest-και-jersey)
- [9. Από Java σε JSON και πίσω: Jackson](#9-από-java-σε-json-και-πίσω-jackson)
- [10. Reflection: πώς «βλέπουν» τα frameworks τον κώδικά μας](#10-reflection-πώς-βλέπουν-τα-frameworks-τον-κώδικά-μας)
- [11. Εργαλεία για να δοκιμάζουμε ένα API](#11-εργαλεία-για-να-δοκιμάζουμε-ένα-api)
- [12. Πώς καλεί μια εφαρμογή ένα web service](#12-πώς-καλεί-μια-εφαρμογή-ένα-web-service)

**[Μέρος Α: Το REST API μιας βιβλιοθήκης](#μέρος-α-το-rest-api-μιας-βιβλιοθήκης)**

- [13. Τι θα φτιάξουμε](#13-τι-θα-φτιάξουμε)
- [14. Η βάση library](#14-η-βάση-library)
- [15. Νέο project: pom.xml, context.xml, web.xml](#15-νέο-project-pomxml-contextxml-webxml)
- [16. Ενεργοποίηση του Jersey: LibraryApplication](#16-ενεργοποίηση-του-jersey-libraryapplication)
- [17. Τα records και το JSON](#17-τα-records-και-το-json)
- [18. Τα repositories](#18-τα-repositories)
- [19. Λάθη σε JSON](#19-λάθη-σε-json)
- [20. Το πρώτο resource: GET βιβλίων](#20-το-πρώτο-resource-get-βιβλίων)
- [21. POST, PUT, DELETE βιβλίων](#21-post-put-delete-βιβλίων)
- [22. Δανεισμοί](#22-δανεισμοί)
- [23. Το API ολοκληρωμένο](#23-το-api-ολοκληρωμένο)

**[Μέρος Β: Το studentlab καλεί τη βιβλιοθήκη](#μέρος-β-το-studentlab-καλεί-τη-βιβλιοθήκη)**

- [24. Η αφετηρία και το σχέδιο](#24-η-αφετηρία-και-το-σχέδιο)
- [25. pom.xml και context.xml](#25-pomxml-και-contextxml)
- [26. Η κλάση Loan του studentlab](#26-η-κλάση-loan-του-studentlab)
- [27. Ο LibraryClient](#27-ο-libraryclient)
- [28. Η σελίδα του φοιτητή](#28-η-σελίδα-του-φοιτητή)
- [29. Δανεισμός και επιστροφή](#29-δανεισμός-και-επιστροφή)
- [30. Η λίστα των βιβλίων με fetch](#30-η-λίστα-των-βιβλίων-με-fetch)
- [31. Εκτέλεση και δοκιμή](#31-εκτέλεση-και-δοκιμή)
- [32. Επέκταση: API key](#32-επέκταση-api-key)
- [33. Επέκταση: CORS](#33-επέκταση-cors)

**[Συχνά προβλήματα](#συχνά-προβλήματα)** · **[Ασκήσεις](#ασκήσεις)**

---

## 1. Από τις σελίδες στα δεδομένα

Στο studentlab, όταν ο browser ζητά `/students`, ο controller φέρνει τους φοιτητές από τη βάση και η JSP φτιάχνει
**HTML**: πίνακες, links, κουμπιά. Τα δεδομένα και η εμφάνιση έρχονται **μαζί**.

Ένα **web service** στέλνει **μόνο τα δεδομένα**, χωρίς εμφάνιση. Το ίδιο request, σε ένα web service, θα έπαιρνε:

```json
[
  { "am": 21390001, "name": "Γιώργος", "surname": "Παπαδόπουλος", "email": "gpap@uniwa.gr" },
  { "am": 21390002, "name": "Μαρία",   "surname": "Νικολάου",     "email": "mnik@uniwa.gr" }
]
```

Αυτό δεν είναι για να το διαβάσει άνθρωπος. Είναι για ένα πρόγραμμα, που θα το χρησιμοποιήσει όπως θέλει: θα το
δείξει σε μια σελίδα με το δικό του στυλ, σε μια εφαρμογή κινητού, ή θα το επεξεργαστεί χωρίς να το δείξει πουθενά.

```mermaid
flowchart LR
    subgraph web["Web εφαρμογή (ό,τι κάναμε ως τώρα)"]
        B1["Browser"] -->|GET /students| S1["Controller + JSP"]
        S1 -->|"HTML"| B1
    end
    subgraph ws["Web service"]
        C1["Σελίδα με JavaScript"] -->|GET /api/students| S2["Resource"]
        C2["Εφαρμογή κινητού"] -->|GET /api/students| S2
        C3["Άλλη εφαρμογή Java"] -->|GET /api/students| S2
        S2 -->|"JSON"| C1
        S2 -->|"JSON"| C2
        S2 -->|"JSON"| C3
    end
```

Γιατί να το θέλουμε:

- **Ένας server, πολλοί clients.** Η ίδια υπηρεσία εξυπηρετεί το site, την εφαρμογή Android, την εφαρμογή iOS. Η
  λογική και η βάση γράφονται **μία** φορά.
- **Εφαρμογές που μιλούν μεταξύ τους.** Το σύστημα της γραμματείας ρωτά το σύστημα της βιβλιοθήκης αν ένας φοιτητής
  έχει επιστρέψει τα βιβλία του. Δύο εφαρμογές, σε διαφορετικούς servers, γραμμένες ίσως σε διαφορετικές γλώσσες.
- **Δημόσια APIs.** Καιρός, χάρτες, πληρωμές: πολλές εταιρείες προσφέρουν τις υπηρεσίες τους ως web services.

Η λέξη **API** (*Application Programming Interface*) σημαίνει γενικά «ο τρόπος με τον οποίο ένα πρόγραμμα
χρησιμοποιεί ένα άλλο». Ένα web service είναι ένα API που δουλεύει πάνω από το HTTP, και συχνά το λέμε απλώς
«το API».

---

## 2. Τι είναι το REST

Το **REST** (*REpresentational State Transfer*) δεν είναι βιβλιοθήκη ούτε πρωτόκολλο. Είναι ένα **σύνολο αρχών**
για το πώς σχεδιάζουμε ένα web service ώστε να χρησιμοποιεί το HTTP όπως φτιάχτηκε. Ένα API που ακολουθεί αυτές τις
αρχές λέγεται **RESTful**.

| Αρχή | Τι σημαίνει | Παράδειγμα |
|------|-------------|------------|
| **Πόροι (resources)** | Όλα είναι «πράγματα» με **όνομα**, όχι ενέργειες. Κάθε πόρος έχει το δικό του URL. | ο φοιτητής 21390001 είναι το `/api/students/21390001` |
| **Αναπαραστάσεις (representations)** | Ο client δεν παίρνει τον ίδιο τον πόρο (τη γραμμή της βάσης) αλλά μια **αναπαράστασή** του, συνήθως σε JSON. | `{"am": 21390001, "name": "Γιώργος", ...}` |
| **Ενιαία διεπαφή (uniform interface)** | Τι κάνουμε στον πόρο το λέει η **μέθοδος** του HTTP, όχι το URL. | `GET` φέρνει, `DELETE` σβήνει, **ίδιο** URL |
| **Χωρίς κατάσταση (stateless)** | Κάθε request περιέχει **ό,τι** χρειάζεται ο server για να το εξυπηρετήσει. Ο server δεν θυμάται τίποτα για τον client ανάμεσα στα requests. | χωρίς session: τα στοιχεία ταυτοποίησης πάνε σε **κάθε** request |
| **Κωδικοί και headers του HTTP** | Το αποτέλεσμα το λέει ο **κωδικός** (201, 404, ...), τη μορφή των δεδομένων ο **header** `Content-Type`. | `404` αν δεν υπάρχει ο φοιτητής, όχι `200` με `{"error": ...}` |

Η πιο σημαντική ιδέα είναι οι δύο πρώτες γραμμές μαζί: **το URL λέει *ποιο* πράγμα, η μέθοδος λέει *τι* κάνουμε σε
αυτό**:

| Request | Σημαίνει |
|---------|----------|
| `GET /api/students` | φέρε μου όλους τους φοιτητές |
| `GET /api/students/21390001` | φέρε μου τον φοιτητή 21390001 |
| `POST /api/students` | φτιάξε έναν νέο φοιτητή (τα στοιχεία του είναι στο body) |
| `PUT /api/students/21390001` | αντικατάστησε τον φοιτητή 21390001 με αυτά τα στοιχεία |
| `DELETE /api/students/21390001` | σβήσε τον φοιτητή 21390001 |

> **Stateless και το προηγούμενο lab.** Στο [lab-sessions-auth.md](lab-sessions-auth.md) η εφαρμογή θυμόταν τον
> χρήστη με ένα **session**. Ένα REST API κατά κανόνα **δεν** χρησιμοποιεί session: ο client στέλνει σε κάθε request
> ένα «κλειδί» (π.χ. `Authorization: Bearer ...` ή ένα API key), και ο server το ελέγχει κάθε φορά. Έτσι οποιοσδήποτε
> από πολλούς servers μπορεί να εξυπηρετήσει οποιοδήποτε request, χωρίς να μοιράζονται sessions.

---

## 3. JSON

Το **JSON** (*JavaScript Object Notation*) είναι η πιο συνηθισμένη μορφή δεδομένων στα REST APIs. Είναι απλό
κείμενο, διαβάζεται από άνθρωπο, και κάθε γλώσσα προγραμματισμού έχει βιβλιοθήκες για να το διαβάσει και να το
γράψει.

```json
{
  "am": 21390001,
  "name": "Γιώργος",
  "active": true,
  "average": 7.5,
  "phone": null,
  "courses": [
    { "id": 1, "title": "Προγραμματισμός Διαδικτύου", "grade": 8 },
    { "id": 2, "title": "Βάσεις Δεδομένων", "grade": null }
  ]
}
```

| JSON | Παράδειγμα | Στη Java |
|------|------------|----------|
| αντικείμενο `{ ... }` | `{"am": 1, "name": "Γιώργος"}` | ένα αντικείμενο (`Student`) ή `Map<String, Object>` |
| πίνακας `[ ... ]` | `[1, 2, 3]` | `List<...>` ή πίνακας |
| κείμενο | `"Γιώργος"` (πάντα με **διπλά** εισαγωγικά) | `String` |
| αριθμός | `21390001`, `7.5` | `int`, `long`, `double`, ... |
| λογική τιμή | `true`, `false` | `boolean` |
| κενό | `null` | `null` |

Κανόνες που συχνά ξεχνάμε: τα **ονόματα** των πεδίων είναι πάντα σε διπλά εισαγωγικά, **δεν** υπάρχουν σχόλια, και
**δεν** επιτρέπεται κόμμα μετά το τελευταίο στοιχείο.

> Παλαιότερα τα web services χρησιμοποιούσαν κυρίως **XML**. Το REST δεν δεσμεύεται σε μορφή: ένα REST API μπορεί να
> δίνει και XML, ή και τα δύο ([ενότητα 6](#6-headers-τι-στέλνω-τι-δέχομαι)). Στην πράξη, σήμερα, σχεδόν πάντα JSON.

---

## 4. Οι μέθοδοι του HTTP

Στα προηγούμενα labs χρησιμοποιήσαμε δύο μεθόδους: **GET** για να δείξουμε μια σελίδα και **POST** για να στείλουμε
μια φόρμα. Οι φόρμες HTML ξέρουν μόνο αυτές τις δύο. Ένα REST API χρησιμοποιεί και τις υπόλοιπες:

| Μέθοδος | Τι κάνει | Σε ποιο URL | Body στο request | Επιτυχία | Safe | Idempotent |
|---------|----------|-------------|------------------|----------|:----:|:----------:|
| `GET`    | φέρνει έναν πόρο ή μια λίστα | `/students`, `/students/1` | όχι | `200 OK` | ✓ | ✓ |
| `HEAD`   | όπως το GET, αλλά μόνο οι headers | ίδια με GET | όχι | `200 OK` | ✓ | ✓ |
| `POST`   | **δημιουργεί** νέο πόρο | τη **συλλογή**: `/students` | ναι | `201 Created` | ✗ | ✗ |
| `PUT`    | **αντικαθιστά** ολόκληρο έναν πόρο | **έναν** πόρο: `/students/1` | ναι | `200 OK` ή `204 No Content` | ✗ | ✓ |
| `PATCH`  | αλλάζει **μέρος** ενός πόρου | **έναν** πόρο: `/students/1` | ναι | `200 OK` ή `204 No Content` | ✗ | όχι απαραίτητα |
| `DELETE` | σβήνει έναν πόρο | **έναν** πόρο: `/students/1` | όχι | `204 No Content` (ή `200 OK`) | ✗ | ✓ |
| `OPTIONS`| ποιες μέθοδοι επιτρέπονται εδώ | οποιοδήποτε | όχι | `200 OK` / `204`, με header `Allow` | ✓ | ✓ |

### 4.1 Safe και idempotent

Δύο ιδιότητες που λένε στον client τι **επιτρέπεται** να κάνει με ένα request, π.χ. αν μπορεί να το ξαναστείλει όταν
χαθεί η απάντηση:

- **Safe** (ασφαλής): το request **δεν αλλάζει τίποτα** στον server, μόνο διαβάζει. Είναι το GET, το HEAD και το
  OPTIONS. Ένας browser, ένα cache, ένα πρόγραμμα που «σκανάρει» links, μπορούν να τα στείλουν όσες φορές θέλουν. Γι'
  αυτό στα προηγούμενα labs η διαγραφή ήταν **POST** και ποτέ link (GET).
- **Idempotent**: αν το ίδιο request σταλεί **μία** ή **δέκα** φορές, η **κατάσταση του server** στο τέλος είναι η
  **ίδια**. Η λέξη έρχεται από τα μαθηματικά: η απόλυτη τιμή είναι idempotent, γιατί `|(|x|)| = |x|`.

Παραδείγματα:

| Request | Idempotent; | Γιατί |
|---------|-------------|-------|
| `PUT /students/1` με `{"name": "Γιώργος", ...}` | ναι | Μετά από 1 ή 10 φορές, ο φοιτητής 1 έχει αυτά ακριβώς τα στοιχεία. |
| `DELETE /students/1` | ναι | Μετά από 1 ή 10 φορές, ο φοιτητής 1 δεν υπάρχει. Το **πρώτο** απαντά `204`, τα επόμενα `404`, αλλά αυτό που μετράει είναι η κατάσταση του server, όχι ο κωδικός της απάντησης. |
| `POST /students` με έναν νέο φοιτητή | **όχι** | 10 φορές = 10 νέοι φοιτητές (ή 9 λάθη «υπάρχει ήδη»). |
| `PATCH /accounts/1` με `{"op": "add", "amount": 50}` | **όχι** | Κάθε φορά προσθέτει άλλα 50. |
| `PATCH /students/1` με `{"email": "new@uniwa.gr"}` | ναι | Κάθε φορά βάζει την ίδια τιμή. |

Γιατί έχει σημασία: όταν ένα request «χαθεί» (π.χ. κόπηκε το Wi‑Fi πριν έρθει η απάντηση), ο client δεν ξέρει αν
έφτασε στον server. Ένα **idempotent** request μπορεί απλώς να το ξαναστείλει. Ένα POST όχι: αν το ξαναστείλει,
ίσως πληρώσει δύο φορές.

> Στις παλιές σημειώσεις θα δείτε τον όρο **nullipotent**: είναι ό,τι το πρότυπο του HTTP (RFC 9110) λέει **safe**.

### 4.2 Οι μέθοδοι μία‑μία

**GET και HEAD.** Το GET φέρνει έναν πόρο (`/students/1`) ή μια συλλογή (`/students`). Φίλτρα, ταξινόμηση και
σελιδοποίηση μπαίνουν ως **query parameters**: `/students?surname=Νικολάου&page=2`. Το HEAD είναι ίδιο, αλλά η
απάντηση έχει μόνο headers, χωρίς body: χρήσιμο για να μάθει ο client αν υπάρχει κάτι ή πόσο μεγάλο είναι, χωρίς να
το κατεβάσει.

**POST.** Δημιουργεί νέο πόρο μέσα σε μια **συλλογή**: `POST /students`, όχι `POST /students/1` (το `1` δεν υπάρχει
ακόμα). Σε επιτυχία απαντά **`201 Created`**, με έναν header **`Location`** που λέει πού βρίσκεται ο νέος πόρος, και
συνήθως με τον νέο πόρο στο body (όπως θα τον έδινε ένα GET):

```http
HTTP/1.1 201 Created
Location: http://localhost:8080/studentlab/api/students/21390003
Content-Type: application/json

{"am": 21390003, "name": "Ελένη", "surname": "Κωστοπούλου", "email": "ekost@uniwa.gr"}
```

**PUT.** **Αντικαθιστά** ολόκληρο τον πόρο με αυτόν που στέλνει ο client. Ό,τι πεδίο λείπει από το body, θεωρείται
ότι ο client θέλει να γίνει κενό. Γίνεται σε **έναν** πόρο· ένα `PUT /students` (σε όλη τη συλλογή) συνήθως
απαντά `405 Method Not Allowed`. Αν ο πόρος δεν υπάρχει, ο server είτε απαντά `404`, είτε τον δημιουργεί με αυτό
το URL (`201`).

**PATCH.** Αλλάζει **μόνο** τα πεδία που στέλνει ο client: `PATCH /students/1` με `{"email": "new@uniwa.gr"}`
αλλάζει μόνο το email. Χρήσιμοι κωδικοί λάθους: **`422 Unprocessable Content`** (το request είναι σωστό JSON, αλλά
τα δεδομένα δεν περνούν τους ελέγχους), **`409 Conflict`** (συγκρούεται με την τρέχουσα κατάσταση), **`412
Precondition Failed`** (ο client έστειλε `If-Match` ή `If-Unmodified-Since`, δηλαδή «άλλαξέ το μόνο αν δεν το έχει
αλλάξει κάποιος άλλος», και κάποιος το είχε αλλάξει).

**DELETE.** Σβήνει έναν πόρο. Σε επιτυχία συνήθως **`204 No Content`** (χωρίς body), ή `200 OK` με τον πόρο που
σβήστηκε. Αν ο server δέχεται τη διαγραφή αλλά θα τη κάνει αργότερα, `202 Accepted`. Μια διαγραφή μπορεί να είναι:

- **hard delete**: η γραμμή φεύγει από τη βάση,
- **soft delete**: η γραμμή μένει, αλλά μια στήλη (π.χ. `deleted_at`) τη σημειώνει ως διαγραμμένη· το API απλώς δεν
  τη δείχνει πια. Χρήσιμο όταν χρειαζόμαστε ιστορικό, ή τη δυνατότητα «αναίρεσης».

Και στις δύο περιπτώσεις το DELETE είναι **idempotent** (4.1).

**OPTIONS.** Ο server απαντά με τον header **`Allow`**: ποιες μέθοδοι επιτρέπονται σε αυτό το URL (π.χ.
`Allow: GET, PUT, DELETE, HEAD, OPTIONS`). Σήμερα το OPTIONS το βλέπουμε κυρίως στο **CORS**: ο browser το στέλνει
μόνος του πριν από ορισμένα requests προς άλλο site ([ενότητα 12](#12-πώς-καλεί-μια-εφαρμογή-ένα-web-service)).

---

## 5. Οι κωδικοί απάντησης σε ένα API

Στο [lab-form](lab-form.md) είδαμε τους βασικούς κωδικούς (200, 302, 400, 404, 405, 500). Σε μια σελίδα HTML ο
κωδικός είναι σχεδόν αόρατος: ο χρήστης βλέπει τη σελίδα. Σε ένα API ο κωδικός είναι **το πρώτο πράγμα** που κοιτάζει
ο client, για να ξέρει αν πέτυχε, και αν όχι, **τι** πήγε στραβά. Ένα API που απαντά πάντα `200` και γράφει
`{"error": "not found"}` στο body αναγκάζει κάθε client να διαβάζει και να ερμηνεύει το body. Αυτό **δεν** κάνουμε.

| Κωδικός | Σημαίνει | Πότε σε ένα API |
|---------|----------|-----------------|
| **200 OK** | πέτυχε, η απάντηση έχει body | GET, ή PUT/PATCH/DELETE που επιστρέφουν τον πόρο |
| **201 Created** | δημιουργήθηκε νέος πόρος | POST, με header `Location` |
| **204 No Content** | πέτυχε, **χωρίς** body | PUT/PATCH/DELETE που δεν επιστρέφουν τίποτα |
| **400 Bad Request** | το request είναι λάθος | JSON που δεν διαβάζεται, λείπει υποχρεωτικό πεδίο, `abc` αντί για αριθμό |
| **401 Unauthorized** | δεν ξέρω **ποιος** είσαι | λείπει ή είναι λάθος το κλειδί/token. (Παρά το όνομα, σημαίνει «not authenticated».) |
| **403 Forbidden** | ξέρω ποιος είσαι, αλλά **δεν** επιτρέπεται | ο χρήστης δεν έχει δικαίωμα σε αυτόν τον πόρο |
| **404 Not Found** | δεν υπάρχει αυτός ο πόρος | `GET /students/99999999` |
| **405 Method Not Allowed** | ο πόρος υπάρχει, η μέθοδος όχι | `PUT /students` (στη συλλογή) |
| **406 Not Acceptable** | δεν μπορώ να απαντήσω στη μορφή που ζητάς | ο client ζήτησε `Accept: application/xml`, ο server δίνει μόνο JSON |
| **409 Conflict** | συγκρούεται με την τρέχουσα κατάσταση | `POST /students` με ΑΜ που υπάρχει ήδη |
| **415 Unsupported Media Type** | δεν καταλαβαίνω τη μορφή που μου στέλνεις | POST με `Content-Type: text/plain` ενώ ο server δέχεται μόνο JSON |
| **422 Unprocessable Content** | το καταλαβαίνω, αλλά τα δεδομένα δεν είναι έγκυρα | σωστό JSON, αλλά email χωρίς `@` |
| **500 Internal Server Error** | λάθος στον **δικό μας** κώδικα | exception που δεν πιάσαμε. **Δεν** στέλνουμε το stack trace στον client. |

Στα λάθη, καλό είναι το body να έχει κι αυτό JSON, με την ίδια μορφή σε όλο το API, ώστε ο client να μπορεί να
δείξει ένα μήνυμα:

```json
{ "status": 404, "error": "Δεν βρέθηκε φοιτητής με ΑΜ 99999999" }
```

> **400 ή 422;** Πολλά APIs χρησιμοποιούν το 400 για όλα τα λάθη δεδομένων. Το 422 είναι πιο ακριβές όταν το request
> είναι **συντακτικά** σωστό αλλά τα **δεδομένα** δεν περνούν τους ελέγχους. Και τα δύο είναι αποδεκτά· σημασία έχει
> το API να είναι **συνεπές**.

---

## 6. Headers: τι στέλνω, τι δέχομαι

Ένα request και μια απάντηση ενός API, όπως ταξιδεύουν στο δίκτυο:

```http
POST /studentlab/api/students HTTP/1.1
Host: localhost:8080
Content-Type: application/json
Accept: application/json

{"am": 21390003, "name": "Ελένη", "surname": "Κωστοπούλου", "email": "ekost@uniwa.gr"}
```

```http
HTTP/1.1 201 Created
Location: http://localhost:8080/studentlab/api/students/21390003
Content-Type: application/json

{"am": 21390003, "name": "Ελένη", "surname": "Κωστοπούλου", "email": "ekost@uniwa.gr"}
```

| Header | Ποιος το στέλνει | Τι λέει |
|--------|------------------|---------|
| `Content-Type` | όποιος στέλνει **body** (client σε POST/PUT, server σε απαντήσεις) | σε τι μορφή είναι το body, π.χ. `application/json` |
| `Accept` | ο client | σε τι μορφή **θέλει** την απάντηση, π.χ. `application/json` ή `application/xml` |
| `Location` | ο server | πού βρίσκεται ένας πόρος (μετά από `201`, ή σε redirect) |
| `Authorization` | ο client | τα στοιχεία ταυτοποίησης, π.χ. `Bearer eyJhbGciOi...` |
| `Allow` | ο server | ποιες μέθοδοι επιτρέπονται (σε `405` και `OPTIONS`) |

Η «συζήτηση» `Accept` ↔ `Content-Type` λέγεται **content negotiation**: ο client λέει τι καταλαβαίνει, και ο server
απαντά σε μία από αυτές τις μορφές. Αν δεν μπορεί καμία, `406 Not Acceptable`. Ανάποδα, αν ο client στέλνει body σε
μορφή που ο server δεν δέχεται, `415 Unsupported Media Type`. (Αν ισχύουν και τα δύο, ο server απαντά `415`: πρώτα
πρέπει να καταλάβει το request, και μετά βλέπει πώς θα απαντήσει.)

Τα `application/json`, `text/html`, `application/xml` λέγονται **media types** (παλαιότερα *MIME types*).

---

## 7. Σχεδιασμός των URLs

Τα URLs ενός REST API είναι **ουσιαστικά** (τα πράγματα), όχι **ρήματα** (οι ενέργειες). Την ενέργεια τη λέει η
μέθοδος.

| Μέθοδος  | URL                         | Τι κάνει |
|----------|-----------------------------|----------|
| `GET`    | `/api/students`             | λίστα φοιτητών |
| `GET`    | `/api/students/{am}`        | ένας φοιτητής |
| `POST`   | `/api/students`             | νέος φοιτητής |
| `PUT`    | `/api/students/{am}`        | αντικατάσταση ενός φοιτητή |
| `PATCH`  | `/api/students/{am}`        | αλλαγή μέρους ενός φοιτητή |
| `DELETE` | `/api/students/{am}`        | διαγραφή ενός φοιτητή |
| `GET`    | `/api/students/{am}/courses`| τα μαθήματα ενός φοιτητή (**υπο‑πόρος**) |
| `GET`    | `/api/students?surname=Νικολάου&page=2` | φίλτρο και σελιδοποίηση με **query parameters** |

Κανόνες:

- **Πληθυντικός** για τις συλλογές: `/students`, όχι `/student`. Ο ένας φοιτητής είναι «ένας από τη συλλογή»:
  `/students/21390001`.
- **Ένα URL ανά πόρο**, για **όλες** τις μεθόδους. Το PUT και το DELETE πηγαίνουν στο ίδιο `/students/{am}` με το GET.
- **Σχέσεις ως υπο‑πόροι**: `/students/{am}/courses`, όχι `/coursesOfStudent?am=...`.
- **Μικρά γράμματα**, και `-` αν χρειάζεται διαχωρισμός λέξεων: `/course-categories`.
- Συχνά μπαίνει **έκδοση** στην αρχή, `/api/v1/students`, ώστε μια μεγάλη αλλαγή στο API (`v2`) να μη «σπάσει»
  τους clients που ήδη το χρησιμοποιούν.

**Anti‑patterns: μην τα κάνετε.** Ρήματα μέσα στο URL, ένα URL ανά ενέργεια:

| Λάθος | Σωστό |
|-------|-------|
| `GET /api/getStudents`, `GET /api/studentList` | `GET /api/students` |
| `POST /api/addStudent` | `POST /api/students` |
| `POST /api/updateStudent` | `PUT /api/students/{am}` |
| `GET /api/deleteStudent?am=1` | `DELETE /api/students/1` |

Το τελευταίο είναι και **επικίνδυνο**: ένα GET πρέπει να είναι safe (4.1), και κάθε crawler ή prefetch του browser
που θα το ακολουθούσε θα έσβηνε δεδομένα.

> Στα προηγούμενα labs είχαμε URLs όπως `/students/new`, `/students/edit` και `/students/delete`. Δεν είναι λάθος:
> εκείνα είναι **σελίδες** μιας web εφαρμογής, και οι φόρμες HTML ξέρουν μόνο GET και POST. Σε ένα **API**
> χρησιμοποιούμε όλες τις μεθόδους του HTTP, και τα URLs μένουν «καθαρά».

---

## 8. Web services στη Java: Jakarta REST και Jersey

### 8.1 REST και SOAP

Στη Java υπάρχουν δύο πρότυπα για web services, και τα δύο μέρος του **Jakarta EE** (πρώην Java EE):

| | **Jakarta REST** (παλιό όνομα **JAX‑RS**) | **Jakarta XML Web Services** (παλιό όνομα **JAX‑WS**) |
|---|---|---|
| Στυλ | REST | SOAP |
| Πρωτόκολλο | HTTP, με τις μεθόδους του (GET, POST, ...) | SOAP: «φάκελος» XML, συνήθως μέσα σε POST του HTTP |
| Μορφή δεδομένων | συνήθως JSON· και XML, κείμενο, ... | μόνο XML |
| Περιγραφή του API | προαιρετική (π.χ. OpenAPI) | υποχρεωτική: αρχείο **WSDL** |
| Annotations | `@Path`, `@GET`, `@POST`, ... | `@WebService`, `@WebMethod` |
| Πού το βλέπουμε | σχεδόν παντού σήμερα | τράπεζες, δημόσιο, παλιά enterprise συστήματα με αυστηρά «συμβόλαια» |

Το **JAX** σημαίνει *Java API for XML*: το όνομα έμεινε από την εποχή που όλα ήταν XML. Με τη μετάβαση στο Jakarta
EE τα επίσημα ονόματα έγιναν **Jakarta REST** και **Jakarta XML Web Services**, αλλά τα παλιά (JAX‑RS, JAX‑WS)
ακούγονται ακόμα παντού.

Εμείς ασχολούμαστε με το **REST**.

### 8.2 Πρότυπο και υλοποίηση

Όπως με τη JDBC ([lab-db, ενότητα 1.1](lab-db.md#11-interfaces-και-υλοποιήσεις)), το Jakarta REST είναι ένα
**πρότυπο**: annotations, interfaces και κανόνες, χωρίς τον κώδικα που κάνει τη δουλειά. Τον κώδικα τον δίνει μια
**υλοποίηση**:

| | JDBC | Jakarta REST |
|---|---|---|
| Το πρότυπο (τι λέει) | `java.sql.*`: `Connection`, `PreparedStatement` | `jakarta.ws.rs.*`: `@Path`, `@GET`, `Response` |
| Η υλοποίηση (ποιος το κάνει) | MySQL Connector/J | **Jersey**, RESTEasy, Apache CXF |

- **Jersey**: η υλοποίηση αναφοράς (*reference implementation*) του προτύπου, από το Eclipse Foundation. Αυτή
  χρησιμοποιούμε.
- **RESTEasy**: της Red Hat· χρησιμοποιείται στα Quarkus και WildFly.
- **Apache CXF**: υποστηρίζει και REST και SOAP.

Ο κώδικάς μας γράφει μόνο annotations του `jakarta.ws.rs`. Αν αλλάξουμε υλοποίηση, ο κώδικας μένει ίδιος.

> **Ο Tomcat δεν έχει Jakarta REST.** Ο Tomcat είναι *servlet container*: υλοποιεί Servlets, JSP και EL, όχι
> ολόκληρο το Jakarta EE. Γι' αυτό το Jersey μπαίνει στο `pom.xml` ως κανονική dependency και ταξιδεύει μέσα στο
> `.war`, όπως ο MySQL driver. (Ένας «πλήρης» application server, όπως ο GlassFish ή ο WildFly, το έχει ήδη.)

### 8.3 Πώς δουλεύει το Jersey μέσα στον Tomcat

Δεν γράφουμε ένα servlet για κάθε URL. Το Jersey φέρνει **ένα** δικό του servlet, το **`ServletContainer`**, που ο
Tomcat το βάζει μπροστά από όλα τα URLs του API, π.χ. `/api/*`. Αυτό το servlet διαβάζει τα annotations των δικών μας
κλάσεων και καλεί τη σωστή μέθοδο.

Οι δικές μας κλάσεις λέγονται **resources** (πόροι), και μοιάζουν κάπως έτσι:

```java
@Path("/students")                                  // το URL της συλλογής, κάτω από το /api
public class StudentResource {

    @GET                                            // GET /api/students
    @Produces(MediaType.APPLICATION_JSON)           // η απάντηση είναι JSON
    public List<Student> list() {
        return StudentRepository.findAll();         // το Jersey τη μετατρέπει σε JSON
    }

    @GET
    @Path("/{am}")                                  // GET /api/students/21390001
    @Produces(MediaType.APPLICATION_JSON)
    public Response get(@PathParam("am") int am) {  // το {am} του URL, ήδη int
        Student student = StudentRepository.findByAm(am);
        if (student == null) {
            return Response.status(Response.Status.NOT_FOUND).build();   // 404
        }
        return Response.ok(student).build();                             // 200 + JSON
    }
}
```

Ένα request, από την αρχή μέχρι το τέλος:

```mermaid
sequenceDiagram
    participant C as Client
    participant T as Tomcat
    participant J as Jersey (ServletContainer)
    participant R as StudentResource
    participant DB as Repository / MySQL
    C->>T: GET /studentlab/api/students/21390001<br/>Accept: application/json
    T->>J: το /api/* ανήκει στο ServletContainer
    J->>J: ποια μέθοδος έχει @Path("/students") + @Path("/{am}") + @GET#59;
    J->>R: get(21390001)
    R->>DB: findByAm(21390001)
    DB-->>R: Student
    R-->>J: Response.ok(student)
    J->>J: Jackson: Student → JSON
    J-->>C: 200 OK<br/>Content-Type: application/json<br/>{"am":21390001, ...}
```

| | Servlet (ό,τι κάναμε ως τώρα) | Resource (Jakarta REST) |
|---|---|---|
| Ποιο URL | `@WebServlet("/students")` | `@Path("/students")`, και `@Path` και στις μεθόδους |
| Ποια μέθοδος | `doGet`, `doPost`, ... (σταθερά ονόματα) | **οποιοδήποτε** όνομα, με `@GET`, `@POST`, `@PUT`, `@DELETE` |
| Παράμετροι | `request.getParameter("am")`, πάντα `String` | `@PathParam("am") int am`, `@QueryParam(...)`: έτοιμες, στον σωστό τύπο |
| Body | διαβάζουμε και «σπάμε» μόνοι μας | ένα όρισμα `Student student`: το JSON γίνεται αντικείμενο αυτόματα |
| Απάντηση | `forward` σε JSP → HTML | επιστρέφουμε αντικείμενο ή `Response` → JSON |
| Κωδικός | `response.sendError(404)` | `Response.status(404)` |

### 8.4 Τα βασικά annotations

| Annotation | Πού | Τι κάνει |
|------------|-----|----------|
| `@ApplicationPath("/api")` | σε μια κλάση `extends Application` | κάτω από ποιο path ζει όλο το API |
| `@Path("/students")` | σε κλάση ή μέθοδο | το URL· στη μέθοδο **προστίθεται** σε αυτό της κλάσης. Μπορεί να έχει μεταβλητές: `/{am}` |
| `@GET`, `@POST`, `@PUT`, `@PATCH`, `@DELETE`, `@HEAD`, `@OPTIONS` | σε μέθοδο | σε ποια μέθοδο του HTTP απαντά |
| `@Produces(MediaType.APPLICATION_JSON)` | σε κλάση ή μέθοδο | σε τι μορφή είναι η απάντηση (`Content-Type`, και έλεγχος του `Accept` → 406) |
| `@Consumes(MediaType.APPLICATION_JSON)` | σε κλάση ή μέθοδο | σε τι μορφή δέχεται το body (έλεγχος του `Content-Type` → 415) |
| `@PathParam("am")` | σε όρισμα | η τιμή του `{am}` του URL |
| `@QueryParam("surname")` | σε όρισμα | η τιμή του `?surname=...` |
| `@DefaultValue("1")` | σε όρισμα, μαζί με `@QueryParam` | τιμή αν η παράμετρος λείπει |
| `@Context` | σε όρισμα ή πεδίο | «δώσε μου» αντικείμενα του περιβάλλοντος: `UriInfo`, `HttpHeaders`, `ServletContext`, ... |

Και η κλάση **`Response`**, για όταν θέλουμε να ελέγξουμε τον κωδικό και τους headers:

```java
return Response.ok(student).build();                               // 200 + body
return Response.created(uri).entity(student).build();              // 201 + Location + body
return Response.noContent().build();                               // 204
return Response.status(Response.Status.NOT_FOUND).build();         // 404
return Response.status(Response.Status.CONFLICT).entity(error).build();   // 409 + body
```

> Ένα resource, από προεπιλογή, δημιουργείται **από την αρχή σε κάθε request**: το Jersey φτιάχνει νέο αντικείμενο,
> καλεί τη μέθοδο, και το πετάει. Γι' αυτό δεν κρατάμε κατάσταση σε πεδία του resource.

---

## 9. Από Java σε JSON και πίσω: Jackson

Το Jersey ξέρει να δρομολογεί requests, αλλά όχι να γράφει JSON. Αυτό το κάνει μια άλλη βιβλιοθήκη, ο **Jackson**,
που το Jersey καλεί αυτόματα όταν η μέθοδος έχει `@Produces` ή `@Consumes` JSON.

| Διαδικασία | Κατεύθυνση | Πότε | Annotation |
|------------|------------|------|------------|
| **Serialization** (ή *marshalling*) | Java → JSON | στέλνουμε δεδομένα στον client (GET) | `@Produces` |
| **Deserialization** (ή *unmarshalling*) | JSON → Java | παίρνουμε δεδομένα από τον client (POST, PUT) | `@Consumes` |

### 9.1 Java → JSON

Ο Jackson κοιτάζει την κλάση και βρίσκει τους **getters**. Κάθε `getXxx()` (ή `isXxx()` για `boolean`) γίνεται ένα
πεδίο `"xxx"` στο JSON:

```java
public class Student {
    private int am;
    private String name;
    public int getAm() { return am; }             // → "am": 21390001
    public String getName() { return name; }      // → "name": "Γιώργος"
}
```

```json
{ "am": 21390001, "name": "Γιώργος" }
```

Μια `List<Student>` γίνεται πίνακας JSON `[ {...}, {...} ]`.

### 9.2 JSON → Java

Ανάποδα, ο Jackson πρέπει να **φτιάξει** ένα αντικείμενο από το JSON. Ο κλασικός τρόπος είναι:

1. δημιουργεί ένα άδειο αντικείμενο με τον **constructor χωρίς ορίσματα**,
2. για κάθε πεδίο του JSON (π.χ. `"name"`) καλεί τον αντίστοιχο **setter** (`setName(...)`).

Άρα η κλάση χρειάζεται constructor χωρίς ορίσματα **και** setters: το πρότυπο **JavaBean**. Η `Student` των
προηγούμενων labs έχει μόνο έναν constructor με ορίσματα και καθόλου setters, οπότε **δεν** θα μπορούσε να «διαβαστεί»
από JSON όπως είναι.

Από τη Java 16 υπάρχει κι ένας πιο σύντομος τρόπος, που ο Jackson υποστηρίζει: τα **records**. Ένα record είναι
μια κλάση που κρατά μόνο δεδομένα, και ο compiler της γράφει μόνος του constructor, «getters», `equals` και
`toString`:

```java
public record StudentDto(int am, String name, String surname, String email) { }
```

Ο Jackson το γράφει σε JSON και το διαβάζει από JSON χωρίς τίποτα άλλο.

### 9.3 Ρυθμίσεις με annotations

| Annotation | Τι κάνει | Παράδειγμα χρήσης |
|------------|----------|-------------------|
| `@JsonProperty("student_id")` | άλλο όνομα στο JSON από αυτό της Java | ένα API που θέλει `snake_case` |
| `@JsonIgnore` | το πεδίο **δεν** γράφεται στο JSON | το `passwordHash` της `User` του [lab-sessions-auth](lab-sessions-auth.md#12-η-κλάση-user): δεν πρέπει να φύγει **ποτέ** σε απάντηση |
| `@JsonInclude(JsonInclude.Include.NON_NULL)` | παραλείπει τα πεδία που είναι `null` | πιο μικρές απαντήσεις |

Το `@JsonIgnore` αξίζει προσοχή: ό,τι έχει getter **φεύγει** στον client. Γι' αυτό συχνά δεν επιστρέφουμε τις ίδιες
κλάσεις που διαβάζουμε από τη βάση, αλλά ειδικές κλάσεις (ή records) μόνο για το API, τα λεγόμενα **DTO** (*Data
Transfer Object*), με ακριβώς τα πεδία που θέλουμε να δείξουμε.

### 9.4 Ο ObjectMapper

Η «καρδιά» του Jackson είναι η κλάση **`ObjectMapper`**. Μέσα από το Jersey δεν τη βλέπουμε ποτέ. Μπορούμε όμως να
τη χρησιμοποιήσουμε και μόνοι μας, π.χ. σε ένα απλό servlet ή σε έναν client:

```java
ObjectMapper mapper = new ObjectMapper();

String json = mapper.writeValueAsString(student);           // Java → JSON
Student s = mapper.readValue(json, Student.class);          // JSON → Java
```

---

## 10. Reflection: πώς «βλέπουν» τα frameworks τον κώδικά μας

Πώς ξέρει το Jersey ότι για το `GET /api/students/5` πρέπει να καλέσει τη μέθοδο `get` της `StudentResource`; Και
πώς ξέρει ο Jackson ότι η `Student` έχει μια `getName()`; Δεν τους το είπαμε πουθενά με κώδικα. Το ανακαλύπτουν
**την ώρα που τρέχει η εφαρμογή**, με το **reflection**.

Το **reflection** είναι ο μηχανισμός της Java με τον οποίο ένα πρόγραμμα μπορεί να «κοιτάξει» μια κλάση την ώρα
που τρέχει: ποιες μεθόδους και πεδία έχει, τι annotations έχουν, και να τα καλέσει, χωρίς να ήξερε τα ονόματά τους
όταν γράφτηκε:

```java
Class<?> c = Student.class;
for (Method m : c.getMethods()) {
    if (m.getName().startsWith("get") && m.getParameterCount() == 0) {
        Object value = m.invoke(student);              // καλεί π.χ. την getName()
        System.out.println(m.getName() + " = " + value);
    }
}
```

Αυτό, σε πολύ απλή μορφή, κάνει ο Jackson. Το Jersey κάνει το ίδιο με τα annotations: όταν ξεκινά η εφαρμογή,
βρίσκει όλες τις κλάσεις με `@Path`, κοιτάζει ποιες μέθοδοί τους έχουν `@GET`, `@POST`, ..., και φτιάχνει έναν
«πίνακα δρομολόγησης». Ο Tomcat κάνει ακριβώς το ίδιο με τα `@WebServlet` και `@WebFilter` των προηγούμενων labs.

Χωρίς reflection θα έπρεπε να δηλώνουμε κάθε URL με το χέρι, και να γράφουμε για κάθε κλάση κώδικα όπως
`json.append("\"name\":\"").append(student.getName())...`. Το τίμημα: τα λάθη φαίνονται **όταν τρέχει** η εφαρμογή
και όχι όταν γίνεται compile. Αν μετονομάσουμε την `getName()` σε `getFirstName()`, ο compiler δεν παραπονιέται, αλλά
το JSON αλλάζει από `"name"` σε `"firstName"`, και κάθε client που περίμενε `"name"` σταματά να δουλεύει.

---

## 11. Εργαλεία για να δοκιμάζουμε ένα API

Ο browser, γράφοντας ένα URL, στέλνει μόνο **GET**. Για POST, PUT και DELETE, και για να ορίσουμε headers και body,
χρειαζόμαστε κάποιο εργαλείο:

| Εργαλείο | Τι είναι |
|----------|----------|
| **curl** | γραμμή εντολών, υπάρχει ήδη σε Linux, macOS και Windows 10/11 |
| **[Bruno](https://www.usebruno.com/)** | εφαρμογή γραφικού περιβάλλοντος, ανοιχτού κώδικα· αποθηκεύει τα requests ως αρχεία μέσα στο project |
| **[Postman](https://www.postman.com/)**, **[Insomnia](https://insomnia.rest/)** | εφαρμογές γραφικού περιβάλλοντος, πολύ διαδεδομένες |
| **[Hoppscotch](https://hoppscotch.io/)** | μέσα στον browser, χωρίς εγκατάσταση (για `localhost` χρειάζεται το browser extension του) |
| **[HTTPie](https://httpie.io/)** | γραμμή εντολών (και web), πιο «φιλικό» από το curl |
| **REST Client** (VS Code), **HTTP Client** (IntelliJ) | αρχεία `.http` μέσα στον editor |

Τα βασικά με το **curl**:

```bash
# GET: η λίστα
curl -i http://localhost:8080/studentlab/api/students

# POST: νέος πόρος, με JSON στο body
curl -i -X POST http://localhost:8080/studentlab/api/students \
     -H "Content-Type: application/json" \
     -d '{"am": 21390003, "name": "Ελένη", "surname": "Κωστοπούλου", "email": "ekost@uniwa.gr"}'

# DELETE
curl -i -X DELETE http://localhost:8080/studentlab/api/students/21390003
```

Το `-i` δείχνει και τους headers της απάντησης (κωδικός, `Content-Type`, `Location`), το `-X` ορίζει τη μέθοδο, το
`-H` έναν header, και το `-d` το body.

> **Στα Windows (cmd)** τα μονά εισαγωγικά δεν δουλεύουν: το JSON γράφεται με διπλά εισαγωγικά, και τα εσωτερικά με
> `\"`: `-d "{\"am\": 21390003, \"name\": \"Ελένη\"}"`. Ή χρησιμοποιήστε ένα από τα γραφικά εργαλεία.

---

## 12. Πώς καλεί μια εφαρμογή ένα web service

Ένα web service έχει νόημα όταν κάποιος το **καλεί**. Αν η εφαρμογή που το καλεί είναι web εφαρμογή (όπως το
studentlab), υπάρχουν δύο τρόποι, που διαφέρουν στο **ποιος** κάνει το request:

```mermaid
flowchart LR
    subgraph A["Από τον browser (client-side)"]
        B1["Browser<br/>JavaScript: fetch()"] -->|"GET /library/api/..."| WS1["Web service"]
        B1 -->|"GET /studentlab/..."| APP1["studentlab"]
    end
    subgraph B["Από τον server (server-side)"]
        B2["Browser"] -->|"GET /studentlab/..."| APP2["studentlab<br/>Java: HttpClient"]
        APP2 -->|"GET /library/api/..."| WS2["Web service"]
    end
```

| | Από τον browser (`fetch` σε JavaScript) | Από τον server (Java: `HttpClient` ή Jakarta REST Client) |
|---|---|---|
| Ποιος κάνει το request | ο browser του χρήστη | ο controller της εφαρμογής μας |
| Πότε | αφού φορτώσει η σελίδα (η σελίδα «γεμίζει» μετά) | πριν φτιαχτεί η σελίδα (η JSP παίρνει έτοιμα δεδομένα) |
| Το web service πρέπει να είναι προσβάσιμο από | τον υπολογιστή του **χρήστη** | τον **server** μας (μπορεί να είναι κρυφό από το internet) |
| Κλειδιά / κωδικοί του API | φαίνονται στον χρήστη (F12): **δεν** βάζουμε μυστικά | μένουν στον server |
| CORS | ισχύει, αν το API είναι σε άλλο origin | δεν ισχύει |
| Παράδειγμα | ένα `<select>` που γεμίζει με τα βιβλία της βιβλιοθήκης, αφού ανοίξει η σελίδα | η σελίδα του φοιτητή δείχνει τα βιβλία που έχει δανειστεί, ήδη έτοιμα στο HTML |

### 12.1 Same‑origin και CORS

Ο browser, για λόγους ασφαλείας, **δεν** αφήνει τη JavaScript μιας σελίδας να διαβάσει απαντήσεις από **άλλο
origin**. **Origin** είναι ο συνδυασμός **πρωτόκολλο + host + θύρα**:

| Σελίδα | API | Ίδιο origin; |
|--------|-----|--------------|
| `http://localhost:8080/studentlab/...` | `http://localhost:8080/library/api/...` | **ναι** (το path δεν μετράει) |
| `http://localhost:8080/studentlab/...` | `http://localhost:9090/library/api/...` | **όχι**: άλλη θύρα |
| `http://localhost:8080/studentlab/...` | `https://api.uniwa.gr/...` | **όχι**: άλλο πρωτόκολλο και host |

Αν το API είναι σε άλλο origin, πρέπει **το ίδιο το API** να πει στον browser ότι επιτρέπει την πρόσβαση, με τον
header **`Access-Control-Allow-Origin`**. Αυτός ο μηχανισμός λέγεται **CORS** (*Cross‑Origin Resource Sharing*).
Για «μη απλά» requests (π.χ. POST με `Content-Type: application/json`, PUT, DELETE), ο browser στέλνει **πρώτα** ένα
`OPTIONS` (*preflight*) για να ρωτήσει αν επιτρέπεται, και μόνο αν πάρει θετική απάντηση στέλνει το πραγματικό
request.

Το CORS αφορά **μόνο** τους browsers. Το curl, το Postman, ή ένας Java client στον server, δεν το ελέγχουν καθόλου.

> **Δύο εφαρμογές στον ίδιο Tomcat** (π.χ. `/studentlab` και `/library` στο `localhost:8080`) έχουν το **ίδιο**
> origin, οπότε στο εργαστήριο το `fetch` δουλεύει χωρίς CORS. Σε πραγματικές συνθήκες το API είναι συνήθως σε άλλο
> host, και το CORS χρειάζεται.

---

# Μέρος Α: Το REST API μιας βιβλιοθήκης

Στο πρώτο μέρος φτιάχνουμε από την αρχή μια **νέα** εφαρμογή, τη **library**: το σύστημα δανεισμού βιβλίων της
βιβλιοθήκης του τμήματος. Δεν έχει καμία σελίδα HTML, μόνο ένα REST API. Έχει τη **δική της** βάση, γιατί σε
πραγματικές συνθήκες θα ήταν ένα ξεχωριστό σύστημα, που θα το είχε φτιάξει και θα το συντηρούσε κάποιος άλλος.

Στο [Μέρος Β](#μέρος-β-το-studentlab-καλεί-τη-βιβλιοθήκη) το studentlab θα γίνει **πελάτης** αυτού του API: η σελίδα
κάθε φοιτητή θα δείχνει τα βιβλία που έχει δανειστεί, και θα μπορεί να δανειστεί ή να επιστρέψει ένα βιβλίο.

## 13. Τι θα φτιάξουμε

```mermaid
flowchart LR
    BR["Browser"] -->|"HTML"| SL["studentlab<br/>/studentlab"]
    SL -->|"JDBC"| DB1[("MySQL<br/>βάση studentlab")]
    SL -->|"HTTP + JSON<br/>(Μέρος Β)"| LIB["library<br/>/library/api"]
    BR -.->|"fetch: GET /books<br/>(Μέρος Β)"| LIB
    LIB -->|"JDBC"| DB2[("MySQL<br/>βάση library")]
```

Οι δύο εφαρμογές τρέχουν στον **ίδιο** Tomcat (`localhost:8080`), με διαφορετικό context path: `/studentlab` και
`/library`. Η library δεν ξέρει τίποτα για τους φοιτητές εκτός από τον **ΑΜ** τους. Δεν διαβάζει τη βάση του
studentlab, και το studentlab δεν διαβάζει τη δική της: μιλούν **μόνο** μέσω HTTP.

### 13.1 Οι πόροι και οι λειτουργίες

Δύο πόροι: τα **βιβλία** (`books`) και οι **δανεισμοί** (`loans`).

| Μέθοδος  | URL (μετά το `/library/api`)         | Τι κάνει                                   | Επιτυχία            | Λάθη                     |
|----------|--------------------------------------|--------------------------------------------|---------------------|--------------------------|
| `GET`    | `/books`                             | όλα τα βιβλία                              | 200                 |                          |
| `GET`    | `/books?q=java`                      | αναζήτηση σε τίτλο και συγγραφέα           | 200                 |                          |
| `GET`    | `/books/{id}`                        | ένα βιβλίο                                 | 200                 | 404                      |
| `POST`   | `/books`                             | νέο βιβλίο                                 | 201 + `Location`    | 400, 409, 415, 422       |
| `PUT`    | `/books/{id}`                        | αλλαγή όλων των στοιχείων ενός βιβλίου     | 200                 | 400, 404, 409, 422       |
| `DELETE` | `/books/{id}`                        | διαγραφή βιβλίου                           | 204                 | 404, 409                 |
| `POST`   | `/loans`                             | δανεισμός: `{"am": ..., "bookId": ...}`    | 201 + `Location`    | 400, 404, 409, 422       |
| `GET`    | `/loans/{id}`                        | ένας δανεισμός                             | 200                 | 404                      |
| `PATCH`  | `/loans/{id}`                        | επιστροφή: `{"returned": true}`            | 200                 | 404, 409, 422            |
| `GET`    | `/students/{am}/loans`               | οι δανεισμοί ενός φοιτητή                  | 200                 |                          |
| `GET`    | `/students/{am}/loans?active=true`   | μόνο όσοι δεν έχουν επιστραφεί             | 200                 |                          |

Οι **κανόνες** της βιβλιοθήκης, που τους ελέγχει το API και όχι ο πελάτης:

- Κάθε βιβλίο έχει `copies` αντίτυπα. Τα **διαθέσιμα** (`available`) δεν αποθηκεύονται: υπολογίζονται κάθε φορά ως
  `copies` μείον τους δανεισμούς που δεν έχουν επιστραφεί.
- Ένας δανεισμός διαρκεί **14 ημέρες**. Αν περάσει η προθεσμία, ο δανεισμός είναι **εκπρόθεσμος** (`overdue`).
- Δανεισμός γίνεται μόνο αν υπάρχει διαθέσιμο αντίτυπο, και μόνο αν ο φοιτητής έχει λιγότερα από **3** βιβλία
  (αλλιώς **409 Conflict**).
- Βιβλίο με αντίτυπα σε δανεισμό **δεν** διαγράφεται, και τα αντίτυπά του δεν μειώνονται κάτω από τα δανεισμένα
  (**409**).
- Κάθε λάθος επιστρέφεται ως **JSON**, με την ίδια μορφή: `{"status": 404, "error": "..."}`.

Μερικές επιλογές σχεδιασμού, με βάση την [ενότητα 7](#7-σχεδιασμός-των-urls):

- **Η επιστροφή είναι `PATCH`**, όχι `DELETE`. Ο δανεισμός δεν σβήνεται όταν επιστρέφεται το βιβλίο: μένει στο
  ιστορικό, απλώς αποκτά ημερομηνία επιστροφής. Αλλάζουμε **ένα** πεδίο του πόρου, άρα `PATCH`.
- **`/students/{am}/loans`** είναι **υπο‑πόρος**: «οι δανεισμοί του φοιτητή 21390001». Θα μπορούσε να είναι και
  `/loans?am=21390001`· και τα δύο είναι σωστά REST.
- **Το `available` το στέλνει ο server**, όχι ο client. Σε `POST`/`PUT` αγνοείται, ακόμα κι αν σταλεί.

### 13.2 Τα αρχεία

```
library/
├── pom.xml                                     Jersey, Jackson, MySQL driver
└── src/main/
    ├── java/gr/uniwa/ice/library/
    │   ├── LibraryApplication.java             ενεργοποιεί το Jersey στο /api
    │   ├── config/
    │   │   └── JacksonConfig.java              ρυθμίσεις JSON (ημερομηνίες)
    │   ├── model/
    │   │   ├── Book.java                       record: ένα βιβλίο
    │   │   ├── Loan.java                       record: ένας δανεισμός
    │   │   ├── LoanRequest.java                record: το body του POST /loans
    │   │   └── LoanUpdate.java                 record: το body του PATCH /loans/{id}
    │   ├── error/
    │   │   ├── ApiError.java                   η μορφή κάθε λάθους σε JSON
    │   │   ├── ApiException.java               «πέτα» ένα λάθος με κωδικό
    │   │   └── ApiExceptionMapper.java         exception → απάντηση JSON
    │   ├── repository/
    │   │   ├── DatabaseConnection.java         όπως στο studentlab
    │   │   ├── BookRepository.java             SQL για τα βιβλία
    │   │   └── LoanRepository.java             SQL για τους δανεισμούς
    │   └── resource/
    │       ├── BookResource.java               /api/books
    │       ├── LoanResource.java               /api/loans
    │       └── StudentLoansResource.java       /api/students/{am}/loans
    └── webapp/
        ├── index.html                          μια σελίδα με links στο API
        ├── META-INF/context.xml                στοιχεία της βάσης library
        └── WEB-INF/web.xml                     σχεδόν άδειο
```

Η αντιστοιχία με το studentlab: τα **resources** παίζουν τον ρόλο των **controllers**, και αντί για JSP έχουμε τον
**Jackson**, που μετατρέπει τα αντικείμενα σε JSON. Τα repositories είναι ίδια με όσα ξέρουμε.

---

## 14. Η βάση library

Συνδεθείτε ως `root` (όπως στην [ενότητα 3 του lab-db](lab-db.md#3-δημιουργία-βάσης-και-χρήστη)) και τρέξτε:

```sql
-- Ως root. Τα κείμενα που στέλνουμε είναι σε UTF-8 (για τους ελληνικούς τίτλους).
SET NAMES utf8mb4;

-- 1. Η βάση και ο χρήστης της (Docker: 'library'@'%')
CREATE DATABASE IF NOT EXISTS library
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;
CREATE USER 'library'@'localhost' IDENTIFIED BY 'library123';
GRANT ALL PRIVILEGES ON library.* TO 'library'@'localhost';
FLUSH PRIVILEGES;

USE library;

-- 2. Τα βιβλία. Το id το δίνει η βάση.
CREATE TABLE books (
    id     INT          PRIMARY KEY AUTO_INCREMENT,
    isbn   VARCHAR(20)  NOT NULL UNIQUE,
    title  VARCHAR(200) NOT NULL,
    author VARCHAR(200) NOT NULL,
    year   INT          NULL,
    copies INT          NOT NULL,
    CHECK (copies >= 0)
);

-- 3. Οι δανεισμοί. returned_at = NULL όσο το βιβλίο δεν έχει επιστραφεί.
CREATE TABLE loans (
    id          INT  PRIMARY KEY AUTO_INCREMENT,
    book_id     INT  NOT NULL,
    student_am  INT  NOT NULL,
    loaned_at   DATE NOT NULL,
    due_at      DATE NOT NULL,
    returned_at DATE NULL,
    FOREIGN KEY (book_id) REFERENCES books (id) ON DELETE CASCADE
);

-- 4. Αρχικά δεδομένα
INSERT INTO books (isbn, title, author, year, copies) VALUES
    ('9780134685991', 'Effective Java', 'Joshua Bloch', 2018, 2),
    ('9781492078005', 'Head First Java', 'Kathy Sierra, Bert Bates', 2022, 3),
    ('9789605123465', 'Βάσεις Δεδομένων', 'Ramez Elmasri, Shamkant Navathe', 2016, 4),
    ('9780596009205', 'Head First Design Patterns', 'Eric Freeman, Elisabeth Robson', 2020, 1),
    ('9789604618474', 'Δίκτυα Υπολογιστών', 'James Kurose, Keith Ross', 2021, 2),
    ('9780132350884', 'Clean Code', 'Robert C. Martin', 2008, 1);

INSERT INTO loans (book_id, student_am, loaned_at, due_at, returned_at) VALUES
    (1, 21390001, CURRENT_DATE - INTERVAL 5 DAY,  CURRENT_DATE + INTERVAL 9 DAY,  NULL),
    (4, 21390001, CURRENT_DATE - INTERVAL 20 DAY, CURRENT_DATE - INTERVAL 6 DAY,  NULL),
    (3, 21390001, CURRENT_DATE - INTERVAL 60 DAY, CURRENT_DATE - INTERVAL 46 DAY, CURRENT_DATE - INTERVAL 50 DAY),
    (6, 21390002, CURRENT_DATE - INTERVAL 2 DAY,  CURRENT_DATE + INTERVAL 12 DAY, NULL);
```

- **`SET NAMES utf8mb4`**: λέει στη MySQL ότι **ο client** στέλνει κείμενο σε UTF‑8. Χωρίς αυτό, αν το τερματικό σας
  δεν είναι ρυθμισμένο σε UTF‑8 (συχνό στα Windows, και στο `docker exec`), οι ελληνικοί τίτλοι αποθηκεύονται
  αλλοιωμένοι (π.χ. `Î’Î¬ÏƒÎµÎ¹Ï‚`), παρόλο που η βάση είναι `utf8mb4`.
- **Δεύτερη βάση, δεύτερος χρήστης.** Ο χρήστης `library` έχει δικαιώματα μόνο στη βάση `library`, όπως ο
  `studentlab` μόνο στη δική του. Αν βρεθεί ο κωδικός της μίας εφαρμογής, η άλλη δεν κινδυνεύει.
- **Ο πίνακας `loans` δεν έχει foreign key στους φοιτητές**: η βάση `library` δεν έχει φοιτητές. Ο `student_am`
  είναι απλώς ένας αριθμός που μας έστειλε ο πελάτης.
- **`ON DELETE CASCADE`**: όταν σβήνεται ένα βιβλίο, σβήνεται και το ιστορικό δανεισμών του. Το API δεν επιτρέπει να
  σβηστεί βιβλίο με **ενεργούς** δανεισμούς ([ενότητα 21](#21-post-put-delete-βιβλίων)).
- **Ημερομηνίες σχετικές με σήμερα** (`CURRENT_DATE - INTERVAL 20 DAY`): όποια μέρα κι αν τρέξετε το script, ο
  φοιτητής `21390001` έχει έναν κανονικό δανεισμό, έναν **εκπρόθεσμο** και έναν επιστραμμένο.

> **Docker:** όπως και στο lab-db, φτιάξτε τον χρήστη ως `'library'@'%'` (και στο `GRANT`).

---

## 15. Νέο project: pom.xml, context.xml, web.xml

Φτιάξτε ένα **νέο** Maven Web Application, όπως στην
[ενότητα 2 του lab-form](lab-form.md#2-δημιουργία-maven-project-web-application), με αυτές τις τιμές:

| Πεδίο            | Τιμή                       |
|------------------|----------------------------|
| Project Name     | `library`                  |
| Group Id         | `gr.uniwa.ice`             |
| Package          | `gr.uniwa.ice.library`     |

### 15.1 Το pom.xml

**Αρχείο:** `pom.xml`

```xml
<?xml version="1.0" encoding="UTF-8"?>
<project xmlns="http://maven.apache.org/POM/4.0.0"
         xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
         xsi:schemaLocation="http://maven.apache.org/POM/4.0.0 https://maven.apache.org/xsd/maven-4.0.0.xsd">
  <modelVersion>4.0.0</modelVersion>

  <groupId>gr.uniwa.ice</groupId>
  <artifactId>library</artifactId>
  <version>1.0-SNAPSHOT</version>
  <packaging>war</packaging>

  <properties>
    <maven.compiler.release>21</maven.compiler.release>
    <project.build.sourceEncoding>UTF-8</project.build.sourceEncoding>
    <!-- Μία έκδοση για όλα τα κομμάτια του Jersey -->
    <jersey.version>3.1.12</jersey.version>
  </properties>

  <dependencies>
    <!-- Servlet API: provided, γιατί το παρέχει ο Tomcat -->
    <dependency>
      <groupId>jakarta.servlet</groupId>
      <artifactId>jakarta.servlet-api</artifactId>
      <version>6.0.0</version>
      <scope>provided</scope>
    </dependency>

    <!-- Jersey: η υλοποίηση του Jakarta REST. ΟΧΙ provided: ο Tomcat δεν το έχει. -->
    <dependency>
      <groupId>org.glassfish.jersey.containers</groupId>
      <artifactId>jersey-container-servlet</artifactId>
      <version>${jersey.version}</version>
    </dependency>
    <!-- Dependency injection: το Jersey το χρειάζεται για να φτιάχνει τα resources -->
    <dependency>
      <groupId>org.glassfish.jersey.inject</groupId>
      <artifactId>jersey-hk2</artifactId>
      <version>${jersey.version}</version>
    </dependency>
    <!-- Jackson μέσα στο Jersey: Java ↔ JSON -->
    <dependency>
      <groupId>org.glassfish.jersey.media</groupId>
      <artifactId>jersey-media-json-jackson</artifactId>
      <version>${jersey.version}</version>
    </dependency>

    <!-- MySQL JDBC driver -->
    <dependency>
      <groupId>com.mysql</groupId>
      <artifactId>mysql-connector-j</artifactId>
      <version>8.4.0</version>
    </dependency>
    <!-- Υποστήριξη java.time (LocalDate) στο Jackson -->
    <dependency>
      <groupId>com.fasterxml.jackson.datatype</groupId>
      <artifactId>jackson-datatype-jsr310</artifactId>
      <version>2.19.1</version>
    </dependency>
  </dependencies>

  <build>
    <finalName>library</finalName>
    <plugins>
      <plugin>
        <groupId>org.apache.maven.plugins</groupId>
        <artifactId>maven-compiler-plugin</artifactId>
        <version>3.13.0</version>
      </plugin>
      <plugin>
        <groupId>org.apache.maven.plugins</groupId>
        <artifactId>maven-war-plugin</artifactId>
        <version>3.4.0</version>
      </plugin>
    </plugins>
  </build>
</project>
```

Σε σχέση με το pom του studentlab:

- **Δεν** έχει JSTL: η library δεν έχει JSP.
- Έχει **τρία** κομμάτια του Jersey, όλα στην ίδια έκδοση (γι' αυτό το `<jersey.version>`):
  - **`jersey-container-servlet`**: ο `ServletContainer` που «κάθεται» μέσα στον Tomcat και παραδίδει τα requests
    στα resources ([ενότητα 8.3](#83-πώς-δουλεύει-το-jersey-μέσα-στον-tomcat)).
  - **`jersey-hk2`**: το dependency injection του Jersey. Χωρίς αυτό η εφαρμογή δεν ξεκινά, με το μήνυμα
    `InjectionManagerFactory not found`.
  - **`jersey-media-json-jackson`**: η σύνδεση Jersey και Jackson. Φέρνει μαζί του και τον ίδιο τον Jackson.
- **`jackson-datatype-jsr310`**: για να ξέρει ο Jackson να γράφει `LocalDate` ([ενότητα 17](#17-τα-records-και-το-json)).
  Η έκδοσή του πρέπει να είναι **ίδια** με του Jackson που φέρνει το Jersey (εδώ 2.19.1). Θα τη δείτε στο
  **Dependencies** του NetBeans, στο `jackson-databind`.
- **Κανένα** από αυτά δεν είναι `provided`: ο Tomcat δεν είναι πλήρης Jakarta EE server, οπότε δεν έχει Jersey. Τα
  jars μπαίνουν στο `WEB-INF/lib` του war ([ενότητα 8.2](#82-πρότυπο-και-υλοποίηση)).

> **Ποια έκδοση του Jersey:** η **3.1.x** υλοποιεί το Jakarta REST 3.1 του Jakarta EE 10, όπως ο Tomcat 10.1. Η
> **4.x** είναι για το Jakarta EE 11 (Tomcat 11). Το project του εργαστηρίου δοκιμάστηκε στον Tomcat 10.1 με τη
> 3.1.12.

Αποθηκεύστε και **Clean and Build**, για να κατέβουν οι βιβλιοθήκες.

### 15.2 Το context.xml

Στο **Web Pages → META-INF → context.xml** (αν δεν υπάρχει, φτιάξτε το):

**Αρχείο:** `src/main/webapp/META-INF/context.xml`

```xml
<?xml version="1.0" encoding="UTF-8"?>
<Context path="/library">

    <!-- Η βάση της βιβλιοθήκης: ΑΛΛΗ βάση, άλλος χρήστης από το studentlab -->
    <Environment name="DB_URL"
                 value="jdbc:mysql://localhost:3306/library?useSSL=false&amp;allowPublicKeyRetrieval=true&amp;serverTimezone=UTC"
                 type="java.lang.String" override="false"/>
    <Environment name="DB_USER" value="library"
                 type="java.lang.String" override="false"/>
    <Environment name="DB_PASSWORD" value="library123"
                 type="java.lang.String" override="false"/>

</Context>
```

Ίδια ιδέα με το [context.xml του lab-db](lab-db.md#7-τα-στοιχεία-σύνδεσης-στο-contextxml): τα στοιχεία της βάσης
έξω από τον κώδικα.

### 15.3 Το web.xml και το index.html

Το Jersey το ρυθμίζουμε με μια κλάση ([ενότητα 16](#16-ενεργοποίηση-του-jersey-libraryapplication)), οπότε το
`web.xml` μένει άδειο:

**Αρχείο:** `src/main/webapp/WEB-INF/web.xml`

```xml
<?xml version="1.0" encoding="UTF-8"?>
<web-app xmlns="https://jakarta.ee/xml/ns/jakartaee"
         xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
         xsi:schemaLocation="https://jakarta.ee/xml/ns/jakartaee
                             https://jakarta.ee/xml/ns/jakartaee/web-app_6_0.xsd"
         version="6.0">
  <!-- Άδειο: το Jersey ρυθμίζεται από την κλάση LibraryApplication (@ApplicationPath) -->
</web-app>
```

Και μια αρχική σελίδα, μόνο για να έχουμε links να κάνουμε κλικ:

**Αρχείο:** `src/main/webapp/index.html`

```html
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>Library API</title>
</head>
<body>
    <h1>Library API</h1>
    <p>Αυτή η εφαρμογή δεν έχει σελίδες, μόνο ένα REST API:</p>
    <ul>
        <li><a href="api/books">api/books</a></li>
        <li><a href="api/students/21390001/loans">api/students/21390001/loans</a></li>
    </ul>
</body>
</html>
```

Από το studentlab αντιγράψτε το **`DatabaseConnection.java`** στο πακέτο `gr.uniwa.ice.library.repository` και
αλλάξτε **μόνο** την πρώτη γραμμή σε `package gr.uniwa.ice.library.repository;`.

---

## 16. Ενεργοποίηση του Jersey: LibraryApplication

**Αρχείο:** `src/main/java/gr/uniwa/ice/library/LibraryApplication.java`

```java
package gr.uniwa.ice.library;

import jakarta.ws.rs.ApplicationPath;
import jakarta.ws.rs.core.Application;
import java.util.Map;

// Όλο το API ζει κάτω από το /api: http://localhost:8080/library/api/...
// Το Jersey βρίσκει μόνο του τις κλάσεις με @Path και @Provider.
@ApplicationPath("/api")
public class LibraryApplication extends Application {

    // Προαιρετικό: κλείνουμε το WADL (μια παλιά XML περιγραφή του API)
    // ώστε να μη γράφει warning στο log κατά την εκκίνηση.
    @Override
    public Map<String, Object> getProperties() {
        return Map.of("jersey.config.server.wadl.disableWadl", true);
    }
}
```

Αυτή η μικρή κλάση κάνει όλη τη ρύθμιση:

- **`extends Application`**: λέει στον Tomcat «εδώ υπάρχει εφαρμογή Jakarta REST». Ο Tomcat, κατά την εκκίνηση,
  ψάχνει τέτοιες κλάσεις και, επειδή στο classpath υπάρχει το Jersey, καταχωρεί αυτόματα τον `ServletContainer` του
  Jersey ως servlet.
- **`@ApplicationPath("/api")`**: το URL pattern αυτού του servlet. Όλα τα resources ζουν κάτω από το
  `/library/api/...`. Το υπόλοιπο της εφαρμογής (π.χ. το `index.html`) σερβίρεται κανονικά από τον Tomcat.
- **Κανένα resource δεν δηλώνεται εδώ.** Αφού η κλάση δεν λέει ποια resources υπάρχουν, το Jersey **ψάχνει** μόνο
  του όλες τις κλάσεις με `@Path` και `@Provider` (με [reflection](#10-reflection-πώς-βλέπουν-τα-frameworks-τον-κώδικά-μας)).
- **`getProperties()`**: προαιρετικό. Κλείνει μια παλιά λειτουργία (το WADL) που αλλιώς γράφει στο Output ένα
  αβλαβές warning `JAXBContext implementation could not be found`.

Αυτό είναι το αντίστοιχο του `@WebServlet`: τότε **εμείς** γράφαμε servlets· τώρα υπάρχει **ένα** servlet, του
Jersey, και εμείς γράφουμε resources.

---

## 17. Τα records και το JSON

Τα δεδομένα που «ταξιδεύουν» ως JSON τα γράφουμε ως **records** ([ενότητα 9](#9-από-java-σε-json-και-πίσω-jackson)):
δεν χρειάζονται setters, και ο Jackson ξέρει να τα διαβάζει και να τα φτιάχνει.

**Αρχείο:** `src/main/java/gr/uniwa/ice/library/model/Book.java`

```java
package gr.uniwa.ice.library.model;

// Ένα βιβλίο, όπως ταξιδεύει ως JSON. Το available το υπολογίζει ο server (copies - ενεργοί δανεισμοί).
// Σε POST/PUT ο client δεν στέλνει id και available: έρχονται null.
public record Book(Integer id, String isbn, String title, String author,
                   Integer year, Integer copies, Integer available) {
}
```

Γιατί `Integer` και όχι `int`; Επειδή ένα πεδίο μπορεί να **λείπει** από το JSON. Αν ο client στείλει
`{"isbn": "...", "title": "..."}` χωρίς `copies`, με `int` ο Jackson θα έβαζε `0`, και δεν θα ξέραμε αν ο client
έστειλε `0` ή τίποτα. Με `Integer` παίρνουμε `null`, και ο έλεγχος της [ενότητας 21](#21-post-put-delete-βιβλίων)
λέει «λείπουν τα αντίτυπα».

**Αρχείο:** `src/main/java/gr/uniwa/ice/library/model/Loan.java`

```java
package gr.uniwa.ice.library.model;

import java.time.LocalDate;

// Ένας δανεισμός. Το returnedAt είναι null όσο το βιβλίο δεν έχει επιστραφεί.
public record Loan(int id, int bookId, String bookTitle, int am,
                   LocalDate loanedAt, LocalDate dueAt, LocalDate returnedAt) {

    // Γίνεται πεδίο "overdue" στο JSON: ο Jackson βλέπει τις μεθόδους isXxx() / getXxx()
    public boolean isOverdue() {
        return returnedAt == null && LocalDate.now().isAfter(dueAt);
    }
}
```

Το JSON ενός δανεισμού:

```json
{"id": 2, "bookId": 4, "bookTitle": "Head First Design Patterns", "am": 21390001,
 "loanedAt": "2026-11-21", "dueAt": "2026-12-05", "returnedAt": null, "overdue": true}
```

Το **`overdue`** δεν είναι πεδίο του record: ο Jackson βλέπει τη μέθοδο `isOverdue()` και τη γράφει ως πεδίο
(όπως τα getters ενός JavaBean). Έτσι κάθε πελάτης παίρνει έτοιμο το «είναι εκπρόθεσμο;», με τον κανόνα της
βιβλιοθήκης, χωρίς να τον ξαναγράψει.

Τα bodies των δύο requests για τους δανεισμούς:

**Αρχείο:** `src/main/java/gr/uniwa/ice/library/model/LoanRequest.java`

```java
package gr.uniwa.ice.library.model;

// Το body του POST /api/loans: {"am": 21390001, "bookId": 3}
public record LoanRequest(Integer am, Integer bookId) {
}
```

**Αρχείο:** `src/main/java/gr/uniwa/ice/library/model/LoanUpdate.java`

```java
package gr.uniwa.ice.library.model;

// Το body του PATCH /api/loans/{id}: {"returned": true}
public record LoanUpdate(Boolean returned) {
}
```

### 17.1 Ημερομηνίες: JacksonConfig

Ο Jackson, όπως έρχεται, **δεν** ξέρει τους τύπους `java.time` (`LocalDate`, `LocalDateTime`). Χωρίς ρύθμιση, κάθε
απάντηση με `Loan` καταλήγει σε **500**, και στο Output:

```
InvalidDefinitionException: Java 8 date/time type `java.time.LocalDate` not supported by default:
add Module "com.fasterxml.jackson.datatype:jackson-datatype-jsr310" to enable handling
```

Το module το βάλαμε ήδη στο pom. Μένει να πούμε στο Jersey να χρησιμοποιεί έναν `ObjectMapper` που το έχει:

**Αρχείο:** `src/main/java/gr/uniwa/ice/library/config/JacksonConfig.java`

```java
package gr.uniwa.ice.library.config;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.SerializationFeature;
import com.fasterxml.jackson.datatype.jsr310.JavaTimeModule;
import jakarta.ws.rs.ext.ContextResolver;
import jakarta.ws.rs.ext.Provider;

/**
 * Ρυθμίζει τον ObjectMapper που χρησιμοποιεί το Jersey:
 * οι LocalDate γράφονται ως "2026-12-11" και όχι ως [2026,12,11].
 */
@Provider
public class JacksonConfig implements ContextResolver<ObjectMapper> {

    private final ObjectMapper mapper = new ObjectMapper()
            .registerModule(new JavaTimeModule())
            .disable(SerializationFeature.WRITE_DATES_AS_TIMESTAMPS);

    @Override
    public ObjectMapper getContext(Class<?> type) {
        return mapper;
    }
}
```

- **`@Provider`**: «αυτή η κλάση δίνει κάτι στο Jersey». Το Jersey τη βρίσκει μόνο του, όπως τα resources.
- **`ContextResolver<ObjectMapper>`**: όταν το Jersey χρειάζεται `ObjectMapper` για να γράψει ή να διαβάσει JSON,
  ρωτά αυτή την κλάση. Της δίνουμε **έναν**, ρυθμισμένο μία φορά.
- **`JavaTimeModule`**: ο Jackson μαθαίνει τους τύπους `java.time`.
- **`WRITE_DATES_AS_TIMESTAMPS` disabled**: χωρίς αυτό, ένα `LocalDate` γράφεται ως πίνακας, `[2026,12,25]`. Με
  αυτό γράφεται ως `"2026-12-25"` (ISO 8601), που το καταλαβαίνει κάθε γλώσσα.

---

## 18. Τα repositories

Τα repositories είναι ίδια με όσα γράψαμε στο [lab-db](lab-db.md): στατικές μέθοδοι, `PreparedStatement`,
try‑with‑resources. Το API δεν αλλάζει τίποτα στον τρόπο που μιλάμε με τη βάση.

**Αρχείο:** `src/main/java/gr/uniwa/ice/library/repository/BookRepository.java`

```java
package gr.uniwa.ice.library.repository;

import gr.uniwa.ice.library.model.Book;
import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.sql.Statement;
import java.sql.Types;
import java.util.ArrayList;
import java.util.List;

public class BookRepository {

    // Κάθε SELECT υπολογίζει και τα διαθέσιμα αντίτυπα: copies μείον όσους δανεισμούς δεν έχουν επιστραφεί
    private static final String SELECT =
            "SELECT b.id, b.isbn, b.title, b.author, b.year, b.copies, "
            + "  b.copies - (SELECT COUNT(*) FROM loans l "
            + "              WHERE l.book_id = b.id AND l.returned_at IS NULL) AS available "
            + "FROM books b ";

    // Όλα τα βιβλία, ή όσα έχουν το q στον τίτλο ή στον συγγραφέα
    public static List<Book> findAll(String q) {
        boolean search = (q != null && !q.isBlank());
        String sql = SELECT + (search ? "WHERE b.title LIKE ? OR b.author LIKE ? " : "") + "ORDER BY b.title";
        List<Book> books = new ArrayList<>();

        try (Connection conn = DatabaseConnection.getConnection();
             PreparedStatement ps = conn.prepareStatement(sql)) {

            if (search) {
                ps.setString(1, "%" + q.trim() + "%");
                ps.setString(2, "%" + q.trim() + "%");
            }
            try (ResultSet rs = ps.executeQuery()) {
                while (rs.next()) {
                    books.add(toBook(rs));
                }
            }

        } catch (SQLException e) {
            throw new RuntimeException("Αποτυχία ανάγνωσης βιβλίων", e);
        }
        return books;
    }

    public static Book findById(int id) {
        return findOne(SELECT + "WHERE b.id = ?", id);
    }

    public static Book findByIsbn(String isbn) {
        return findOne(SELECT + "WHERE b.isbn = ?", isbn);
    }

    // INSERT. Επιστρέφει το id που έδωσε η βάση (AUTO_INCREMENT).
    public static int insert(Book book) {
        String sql = "INSERT INTO books (isbn, title, author, year, copies) VALUES (?, ?, ?, ?, ?)";

        try (Connection conn = DatabaseConnection.getConnection();
             PreparedStatement ps = conn.prepareStatement(sql, Statement.RETURN_GENERATED_KEYS)) {

            fill(ps, book);
            ps.executeUpdate();
            try (ResultSet keys = ps.getGeneratedKeys()) {   // το νέο id
                keys.next();
                return keys.getInt(1);
            }

        } catch (SQLException e) {
            throw new RuntimeException("Αποτυχία αποθήκευσης βιβλίου", e);
        }
    }

    public static void update(int id, Book book) {
        String sql = "UPDATE books SET isbn = ?, title = ?, author = ?, year = ?, copies = ? WHERE id = ?";

        try (Connection conn = DatabaseConnection.getConnection();
             PreparedStatement ps = conn.prepareStatement(sql)) {

            fill(ps, book);
            ps.setInt(6, id);
            ps.executeUpdate();

        } catch (SQLException e) {
            throw new RuntimeException("Αποτυχία αλλαγής βιβλίου " + id, e);
        }
    }

    // DELETE. Οι παλιοί δανεισμοί του σβήνονται μαζί (ON DELETE CASCADE).
    public static void delete(int id) {
        try (Connection conn = DatabaseConnection.getConnection();
             PreparedStatement ps = conn.prepareStatement("DELETE FROM books WHERE id = ?")) {

            ps.setInt(1, id);
            ps.executeUpdate();

        } catch (SQLException e) {
            throw new RuntimeException("Αποτυχία διαγραφής βιβλίου " + id, e);
        }
    }

    // Οι 5 πρώτες παράμετροι, κοινές για INSERT και UPDATE
    private static void fill(PreparedStatement ps, Book book) throws SQLException {
        ps.setString(1, book.isbn().trim());
        ps.setString(2, book.title().trim());
        ps.setString(3, book.author().trim());
        if (book.year() == null) {
            ps.setNull(4, Types.INTEGER);          // το έτος είναι προαιρετικό
        } else {
            ps.setInt(4, book.year());
        }
        ps.setInt(5, book.copies());
    }

    private static Book findOne(String sql, Object key) {
        try (Connection conn = DatabaseConnection.getConnection();
             PreparedStatement ps = conn.prepareStatement(sql)) {

            ps.setObject(1, key);
            try (ResultSet rs = ps.executeQuery()) {
                return rs.next() ? toBook(rs) : null;
            }

        } catch (SQLException e) {
            throw new RuntimeException("Αποτυχία ανάγνωσης βιβλίου " + key, e);
        }
    }

    private static Book toBook(ResultSet rs) throws SQLException {
        return new Book(
                rs.getInt("id"),
                rs.getString("isbn"),
                rs.getString("title"),
                rs.getString("author"),
                rs.getObject("year", Integer.class),       // null αν η στήλη είναι NULL
                rs.getInt("copies"),
                rs.getInt("available"));
    }
}
```

Δύο νέα σημεία:

- **Το `available` το υπολογίζει η SQL**, με ένα υπο‑ερώτημα (`SELECT COUNT(*) ...`) για κάθε βιβλίο. Αν το
  αποθηκεύαμε σε στήλη, θα έπρεπε να το ενημερώνουμε σε κάθε δανεισμό και επιστροφή, και μια ξεχασμένη ενημέρωση θα
  έδινε λάθος αριθμό.
- **`Statement.RETURN_GENERATED_KEYS`**: στο studentlab ο ΑΜ το έδινε ο χρήστης. Εδώ το `id` το δίνει η βάση
  (`AUTO_INCREMENT`), και το χρειαζόμαστε για να απαντήσουμε στο `POST` με το νέο βιβλίο και το `Location` του. Το
  `getGeneratedKeys()` επιστρέφει ένα `ResultSet` με τα νέα κλειδιά.

**Αρχείο:** `src/main/java/gr/uniwa/ice/library/repository/LoanRepository.java`

```java
package gr.uniwa.ice.library.repository;

import gr.uniwa.ice.library.model.Loan;
import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.sql.Statement;
import java.time.LocalDate;
import java.util.ArrayList;
import java.util.List;

public class LoanRepository {

    public static final int LOAN_DAYS = 14;   // διάρκεια δανεισμού

    // JOIN με τα βιβλία, για να έχει κάθε δανεισμός και τον τίτλο
    private static final String SELECT =
            "SELECT l.id, l.book_id, b.title, l.student_am, l.loaned_at, l.due_at, l.returned_at "
            + "FROM loans l JOIN books b ON b.id = l.book_id ";

    // Οι δανεισμοί ενός φοιτητή (όλοι, ή μόνο όσοι δεν έχουν επιστραφεί), οι νεότεροι πρώτοι
    public static List<Loan> findByStudent(int am, boolean activeOnly) {
        String sql = SELECT + "WHERE l.student_am = ? "
                + (activeOnly ? "AND l.returned_at IS NULL " : "")
                + "ORDER BY l.loaned_at DESC, l.id DESC";
        List<Loan> loans = new ArrayList<>();

        try (Connection conn = DatabaseConnection.getConnection();
             PreparedStatement ps = conn.prepareStatement(sql)) {

            ps.setInt(1, am);
            try (ResultSet rs = ps.executeQuery()) {
                while (rs.next()) {
                    loans.add(toLoan(rs));
                }
            }

        } catch (SQLException e) {
            throw new RuntimeException("Αποτυχία ανάγνωσης δανεισμών του " + am, e);
        }
        return loans;
    }

    public static Loan findById(int id) {
        try (Connection conn = DatabaseConnection.getConnection();
             PreparedStatement ps = conn.prepareStatement(SELECT + "WHERE l.id = ?")) {

            ps.setInt(1, id);
            try (ResultSet rs = ps.executeQuery()) {
                return rs.next() ? toLoan(rs) : null;
            }

        } catch (SQLException e) {
            throw new RuntimeException("Αποτυχία ανάγνωσης δανεισμού " + id, e);
        }
    }

    // Πόσα βιβλία έχει τώρα ο φοιτητής (για το όριο των 3)
    public static int countActiveByStudent(int am) {
        return count("SELECT COUNT(*) FROM loans WHERE student_am = ? AND returned_at IS NULL", am);
    }

    // Πόσα αντίτυπα του βιβλίου είναι τώρα δανεισμένα
    public static int countActiveByBook(int bookId) {
        return count("SELECT COUNT(*) FROM loans WHERE book_id = ? AND returned_at IS NULL", bookId);
    }

    // Νέος δανεισμός από σήμερα, με προθεσμία LOAN_DAYS ημέρες. Επιστρέφει το νέο id.
    public static int insert(int am, int bookId) {
        String sql = "INSERT INTO loans (book_id, student_am, loaned_at, due_at) VALUES (?, ?, ?, ?)";
        LocalDate today = LocalDate.now();

        try (Connection conn = DatabaseConnection.getConnection();
             PreparedStatement ps = conn.prepareStatement(sql, Statement.RETURN_GENERATED_KEYS)) {

            ps.setInt(1, bookId);
            ps.setInt(2, am);
            ps.setObject(3, today);                        // LocalDate → DATE
            ps.setObject(4, today.plusDays(LOAN_DAYS));
            ps.executeUpdate();
            try (ResultSet keys = ps.getGeneratedKeys()) {
                keys.next();
                return keys.getInt(1);
            }

        } catch (SQLException e) {
            throw new RuntimeException("Αποτυχία δανεισμού βιβλίου " + bookId, e);
        }
    }

    // Επιστροφή: βάζει τη σημερινή ημερομηνία στο returned_at
    public static void markReturned(int id) {
        try (Connection conn = DatabaseConnection.getConnection();
             PreparedStatement ps = conn.prepareStatement(
                     "UPDATE loans SET returned_at = ? WHERE id = ? AND returned_at IS NULL")) {

            ps.setObject(1, LocalDate.now());
            ps.setInt(2, id);
            ps.executeUpdate();

        } catch (SQLException e) {
            throw new RuntimeException("Αποτυχία επιστροφής δανεισμού " + id, e);
        }
    }

    private static int count(String sql, int key) {
        try (Connection conn = DatabaseConnection.getConnection();
             PreparedStatement ps = conn.prepareStatement(sql)) {

            ps.setInt(1, key);
            try (ResultSet rs = ps.executeQuery()) {
                rs.next();
                return rs.getInt(1);
            }

        } catch (SQLException e) {
            throw new RuntimeException("Αποτυχία μέτρησης δανεισμών", e);
        }
    }

    private static Loan toLoan(ResultSet rs) throws SQLException {
        return new Loan(
                rs.getInt("id"),
                rs.getInt("book_id"),
                rs.getString("title"),
                rs.getInt("student_am"),
                rs.getObject("loaned_at", LocalDate.class),     // DATE → LocalDate
                rs.getObject("due_at", LocalDate.class),
                rs.getObject("returned_at", LocalDate.class));  // null αν δεν έχει επιστραφεί
    }
}
```

- **`setObject(LocalDate)` / `getObject(..., LocalDate.class)`**: ο MySQL driver μετατρέπει απευθείας `LocalDate`
  ⇄ `DATE`, χωρίς το παλιό `java.sql.Date`.
- **`markReturned`** έχει `AND returned_at IS NULL`: ένα βιβλίο δεν «επιστρέφεται» δεύτερη φορά, ακόμα κι αν κάποιος
  καλέσει τη μέθοδο χωρίς έλεγχο.

---

## 19. Λάθη σε JSON

Πριν από τα resources, αποφασίζουμε πώς απαντά το API όταν κάτι πάει στραβά. Ένας browser δείχνει τη σελίδα λάθους
του Tomcat σε έναν άνθρωπο. Ένα **πρόγραμμα** όμως περιμένει JSON, και με την **ίδια** μορφή σε κάθε λάθος:

```json
{"status": 422, "error": "Μη έγκυρα στοιχεία βιβλίου.",
 "fields": {"title": "Ο τίτλος είναι υποχρεωτικός.", "copies": "Τα αντίτυπα πρέπει να είναι τουλάχιστον 1."}}
```

Η μορφή, ως record:

**Αρχείο:** `src/main/java/gr/uniwa/ice/library/error/ApiError.java`

```java
package gr.uniwa.ice.library.error;

import com.fasterxml.jackson.annotation.JsonInclude;
import java.util.Map;

// Η μορφή ΚΑΘΕ λάθους του API: {"status": 404, "error": "...", "fields": {...}}
@JsonInclude(JsonInclude.Include.NON_NULL)   // χωρίς "fields": null όταν δεν υπάρχουν
public record ApiError(int status, String error, Map<String, String> fields) {
}
```

Ένα exception που κουβαλά τον κωδικό. Τα resources θα το «πετούν» όπου χρειάζεται (`throw new ApiException(404, ...)`),
χωρίς να φτιάχνουν μόνα τους την απάντηση:

**Αρχείο:** `src/main/java/gr/uniwa/ice/library/error/ApiException.java`

```java
package gr.uniwa.ice.library.error;

import java.util.Map;

// Ένα λάθος που πρέπει να φτάσει στον client με συγκεκριμένο κωδικό (404, 409, 422, ...)
public class ApiException extends RuntimeException {

    private final int status;
    private final Map<String, String> fields;   // λάθη ανά πεδίο (για το 422), αλλιώς null

    public ApiException(int status, String message) {
        this(status, message, null);
    }

    public ApiException(int status, String message, Map<String, String> fields) {
        super(message);
        this.status = status;
        this.fields = fields;
    }

    public int getStatus() {
        return status;
    }

    public Map<String, String> getFields() {
        return fields;
    }
}
```

Και αυτός που μετατρέπει **κάθε** exception σε απάντηση JSON:

**Αρχείο:** `src/main/java/gr/uniwa/ice/library/error/ApiExceptionMapper.java`

```java
package gr.uniwa.ice.library.error;

import com.fasterxml.jackson.core.JsonProcessingException;
import com.fasterxml.jackson.databind.JsonMappingException;
import jakarta.ws.rs.WebApplicationException;
import jakarta.ws.rs.core.MediaType;
import jakarta.ws.rs.core.Response;
import jakarta.ws.rs.ext.ExceptionMapper;
import jakarta.ws.rs.ext.Provider;
import java.util.Map;

// Το Jersey καλεί αυτή την κλάση για ΚΑΘΕ exception που ξεφεύγει από ένα resource,
// και στέλνει στον client ό,τι επιστρέψει η toResponse: ένα λάθος σε JSON.
@Provider
public class ApiExceptionMapper implements ExceptionMapper<Exception> {

    @Override
    public Response toResponse(Exception e) {
        ApiError body;

        if (e instanceof ApiException api) {
            // 1. Τα δικά μας λάθη: ο κωδικός και το μήνυμα που ορίσαμε
            body = new ApiError(api.getStatus(), api.getMessage(), api.getFields());
        } else if (e instanceof JsonProcessingException json) {
            // 2. Το body δεν διαβάζεται ως JSON: συντακτικό λάθος, άγνωστο πεδίο,
            //    λάθος τύπος ("copies": "πολλά"). Φταίει ο client, άρα 400.
            Map<String, String> fields = null;
            if (json instanceof JsonMappingException m && !m.getPath().isEmpty()) {
                String field = m.getPath().get(m.getPath().size() - 1).getFieldName();
                if (field != null) {
                    fields = Map.of(field, "Άγνωστο πεδίο ή λάθος τύπος τιμής.");
                }
            }
            body = new ApiError(400, "Μη έγκυρο JSON στο body του request.", fields);
        } else if (e instanceof WebApplicationException web) {
            // 3. Λάθη του ίδιου του Jersey: άγνωστο URL (404), λάθος μέθοδος (405),
            //    λάθος Content-Type (415), Accept που δεν υποστηρίζουμε (406), ...
            int status = web.getResponse().getStatus();
            body = new ApiError(status, web.getResponse().getStatusInfo().getReasonPhrase(), null);
        } else {
            // 4. Οτιδήποτε άλλο είναι bug ή πρόβλημα της βάσης: 500, ΧΩΡΙΣ λεπτομέρειες στον client
            e.printStackTrace();   // οι λεπτομέρειες στο log του Tomcat
            body = new ApiError(500, "Εσωτερικό σφάλμα του server", null);
        }

        return Response.status(body.status()).type(MediaType.APPLICATION_JSON).entity(body).build();
    }
}
```

Ένα **`ExceptionMapper<E>`** είναι για το Jersey ό,τι είναι οι `<error-page>` του `web.xml` για τον Tomcat: όταν
ένα exception τύπου `E` (ή υποκλάσης του) βγει από ένα resource, το Jersey καλεί την `toResponse` και στέλνει ό,τι
επιστρέψει. Με `E = Exception` πιάνουμε τα πάντα, και ξεχωρίζουμε τέσσερις περιπτώσεις:

1. **`ApiException`**: τα δικά μας λάθη (404, 409, 422), με το δικό μας μήνυμα.
2. **`JsonProcessingException`**: ο Jackson δεν μπόρεσε να διαβάσει το body (σπασμένο JSON, άγνωστο πεδίο,
   `"copies": "πολλά"`). Φταίει ο client: **400**. Αν ο Jackson ξέρει σε ποιο πεδίο έγινε το λάθος, το λέμε.
3. **`WebApplicationException`**: λάθη που «πετά» το ίδιο το Jersey: άγνωστο URL (**404**), μέθοδος που δεν
   υποστηρίζεται (**405**), `Accept` που δεν μπορούμε να ικανοποιήσουμε (**406**), body που δεν είναι JSON
   (**415**). Κρατάμε τον κωδικό, απλώς τον τυλίγουμε σε JSON.
4. **Οτιδήποτε άλλο** (π.χ. `RuntimeException` από ένα repository επειδή έπεσε η βάση): **500**. Οι λεπτομέρειες
   πάνε στο log, **όχι** στον client: ένα μήνυμα όπως `Access denied for user 'library'` λέει σε έναν επιτιθέμενο
   περισσότερα απ' όσα πρέπει (όπως στη [σελίδα λάθους του lab-sessions-auth](lab-sessions-auth.md#21-επέκταση-μία-σελίδα-λάθους)).

---

## 20. Το πρώτο resource: GET βιβλίων

Ξεκινάμε το `BookResource` μόνο με τις δύο `GET`:

**Αρχείο:** `src/main/java/gr/uniwa/ice/library/resource/BookResource.java` (πρώτη μορφή)

```java
package gr.uniwa.ice.library.resource;

import gr.uniwa.ice.library.error.ApiException;
import gr.uniwa.ice.library.model.Book;
import gr.uniwa.ice.library.repository.BookRepository;
import jakarta.ws.rs.Consumes;
import jakarta.ws.rs.GET;
import jakarta.ws.rs.Path;
import jakarta.ws.rs.PathParam;
import jakarta.ws.rs.Produces;
import jakarta.ws.rs.QueryParam;
import jakarta.ws.rs.core.MediaType;
import java.util.List;

@Path("/books")                              // /api/books
@Produces(MediaType.APPLICATION_JSON)        // όλες οι μέθοδοι απαντούν JSON...
@Consumes(MediaType.APPLICATION_JSON)        // ...και δέχονται JSON (όσες έχουν body)
public class BookResource {

    // GET /api/books  ή  GET /api/books?q=java
    @GET
    public List<Book> list(@QueryParam("q") String q) {
        return BookRepository.findAll(q);
    }

    // GET /api/books/3
    @GET
    @Path("/{id}")
    public Book get(@PathParam("id") int id) {
        return findOr404(id);
    }

    private Book findOr404(int id) {
        Book book = BookRepository.findById(id);
        if (book == null) {
            throw new ApiException(404, "Δεν υπάρχει βιβλίο με id " + id);
        }
        return book;
    }
}
```

Σύγκριση με έναν controller του studentlab:

| Controller (servlet)                                    | Resource (Jakarta REST)                         |
|---------------------------------------------------------|-------------------------------------------------|
| `@WebServlet("/students/*")`                            | `@Path("/books")` και `@Path("/{id}")`          |
| `doGet(request, response)`                              | οποιαδήποτε μέθοδος με `@GET`                   |
| `request.getPathInfo()` → `substring` → `parseInt`      | `@PathParam("id") int id`                       |
| `request.getParameter("q")`                             | `@QueryParam("q") String q`                     |
| `setAttribute` + `forward` σε JSP                       | `return book;` (ο Jackson γράφει JSON)          |
| `response.sendError(404, ...)`                          | `throw new ApiException(404, ...)`              |

Το `@PathParam("id") int id` κάνει και τον έλεγχο που κάναμε με το `parseIntOrNull`: το `/api/books/abc` δεν ταιριάζει
σε `int`, και το Jersey απαντά μόνο του **404**.

### 20.1 Δοκιμή

**Run** το project. Ανοίξτε στον browser <http://localhost:8080/library/api/books>. Ο Firefox δείχνει το JSON
μορφοποιημένο· ο Chrome ως απλό κείμενο. Με curl ([ενότητα 11](#11-εργαλεία-για-να-δοκιμάζουμε-ένα-api)):

```bash
curl -i http://localhost:8080/library/api/books
curl -i "http://localhost:8080/library/api/books?q=head"
curl -i http://localhost:8080/library/api/books/4
curl -i http://localhost:8080/library/api/books/99      # 404, σε JSON
curl -i http://localhost:8080/library/api/nothing       # 404 του Jersey, κι αυτό σε JSON
curl -i -H "Accept: application/xml" http://localhost:8080/library/api/books    # 406
```

Στο `GET /books/4` το `available` είναι `0`: το μοναδικό αντίτυπο είναι δανεισμένο (στον `21390001`, και
εκπρόθεσμο).

---

## 21. POST, PUT, DELETE βιβλίων

Η τελική μορφή του `BookResource`, με τις μεθόδους που **αλλάζουν** δεδομένα:

**Αρχείο:** `src/main/java/gr/uniwa/ice/library/resource/BookResource.java`

```java
package gr.uniwa.ice.library.resource;

import gr.uniwa.ice.library.error.ApiException;
import gr.uniwa.ice.library.model.Book;
import gr.uniwa.ice.library.repository.BookRepository;
import gr.uniwa.ice.library.repository.LoanRepository;
import jakarta.ws.rs.Consumes;
import jakarta.ws.rs.DELETE;
import jakarta.ws.rs.GET;
import jakarta.ws.rs.POST;
import jakarta.ws.rs.PUT;
import jakarta.ws.rs.Path;
import jakarta.ws.rs.PathParam;
import jakarta.ws.rs.Produces;
import jakarta.ws.rs.QueryParam;
import jakarta.ws.rs.core.Context;
import jakarta.ws.rs.core.MediaType;
import jakarta.ws.rs.core.Response;
import jakarta.ws.rs.core.UriInfo;
import java.net.URI;
import java.time.Year;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

@Path("/books")                              // /api/books
@Produces(MediaType.APPLICATION_JSON)        // όλες οι μέθοδοι απαντούν JSON...
@Consumes(MediaType.APPLICATION_JSON)        // ...και δέχονται JSON (όσες έχουν body)
public class BookResource {

    // GET /api/books  ή  GET /api/books?q=java
    @GET
    public List<Book> list(@QueryParam("q") String q) {
        return BookRepository.findAll(q);
    }

    // GET /api/books/3
    @GET
    @Path("/{id}")
    public Book get(@PathParam("id") int id) {
        return findOr404(id);
    }

    // POST /api/books  → 201 Created + Location
    @POST
    public Response create(Book book, @Context UriInfo uriInfo) {
        validate(book);
        if (BookRepository.findByIsbn(book.isbn().trim()) != null) {
            throw new ApiException(409, "Υπάρχει ήδη βιβλίο με ISBN " + book.isbn().trim());
        }

        int id = BookRepository.insert(book);

        // Location: http://localhost:8080/library/api/books/<νέο id>
        URI location = uriInfo.getAbsolutePathBuilder().path(String.valueOf(id)).build();
        return Response.created(location).entity(BookRepository.findById(id)).build();
    }

    // PUT /api/books/3  → αντικατάσταση όλων των στοιχείων
    @PUT
    @Path("/{id}")
    public Book update(@PathParam("id") int id, Book book) {
        findOr404(id);
        validate(book);

        Book sameIsbn = BookRepository.findByIsbn(book.isbn().trim());
        if (sameIsbn != null && sameIsbn.id() != id) {
            throw new ApiException(409, "Υπάρχει ήδη άλλο βιβλίο με ISBN " + book.isbn().trim());
        }
        int loaned = LoanRepository.countActiveByBook(id);
        if (book.copies() < loaned) {
            throw new ApiException(409, "Δεν γίνεται λιγότερα από " + loaned + " αντίτυπα: τόσα είναι δανεισμένα.");
        }

        BookRepository.update(id, book);
        return BookRepository.findById(id);
    }

    // DELETE /api/books/3  → 204 No Content
    @DELETE
    @Path("/{id}")
    public Response delete(@PathParam("id") int id) {
        findOr404(id);
        if (LoanRepository.countActiveByBook(id) > 0) {
            throw new ApiException(409, "Το βιβλίο έχει αντίτυπα σε δανεισμό και δεν μπορεί να διαγραφεί.");
        }
        BookRepository.delete(id);
        return Response.noContent().build();
    }

    private Book findOr404(int id) {
        Book book = BookRepository.findById(id);
        if (book == null) {
            throw new ApiException(404, "Δεν υπάρχει βιβλίο με id " + id);
        }
        return book;
    }

    // Έλεγχος των πεδίων. Αν κάτι δεν πάει καλά: 422 με τα λάθη ανά πεδίο.
    private void validate(Book book) {
        if (book == null) {
            throw new ApiException(400, "Λείπει το βιβλίο από το body του request.");
        }
        Map<String, String> errors = new LinkedHashMap<>();
        if (isBlank(book.isbn())) {
            errors.put("isbn", "Το ISBN είναι υποχρεωτικό.");
        } else if (book.isbn().trim().length() > 20) {
            errors.put("isbn", "Το ISBN έχει έως 20 χαρακτήρες.");
        }
        if (isBlank(book.title())) {
            errors.put("title", "Ο τίτλος είναι υποχρεωτικός.");
        }
        if (isBlank(book.author())) {
            errors.put("author", "Ο συγγραφέας είναι υποχρεωτικός.");
        }
        if (book.year() != null && (book.year() < 1450 || book.year() > Year.now().getValue())) {
            errors.put("year", "Μη έγκυρο έτος.");
        }
        if (book.copies() == null || book.copies() < 1) {
            errors.put("copies", "Τα αντίτυπα πρέπει να είναι τουλάχιστον 1.");
        }
        if (!errors.isEmpty()) {
            throw new ApiException(422, "Μη έγκυρα στοιχεία βιβλίου.", errors);
        }
    }

    private static boolean isBlank(String value) {
        return value == null || value.isBlank();
    }
}
```

Τα σημεία που διαφέρουν από έναν controller φόρμας:

- **Το body γίνεται παράμετρος.** Το `create(Book book, ...)`: μια παράμετρος **χωρίς** annotation είναι το body του
  request. Το Jersey βλέπει `Content-Type: application/json` και ζητά από τον Jackson να φτιάξει ένα `Book`. Δεν
  υπάρχει `getParameter`.
- **`@Context UriInfo`**: πληροφορίες για το URL του request, για να φτιάξουμε το `Location` του νέου πόρου
  (`.../api/books/7`) χωρίς να γράψουμε με το χέρι host, θύρα και context path.
- **`Response.created(location).entity(...)`**: όταν θέλουμε κωδικό διαφορετικό από 200, επιστρέφουμε `Response`
  αντί για το αντικείμενο. `created` = **201** με header `Location`· `noContent()` = **204** χωρίς body.
- **Η επικύρωση** είναι η ίδια ιδέα με τη `validate()` του `Student` στο [lab-form](lab-form.md): ένα `Map` με λάθη
  ανά πεδίο. Αντί να ξαναδείξουμε τη φόρμα, απαντάμε **422** με το `Map` στο `fields`.
- **Η σειρά των ελέγχων** δίνει και τη σειρά των κωδικών: πρώτα **404** (υπάρχει ο πόρος;), μετά **422** (είναι
  σωστά τα δεδομένα;), μετά **409** (συγκρούονται με την κατάσταση του server, π.χ. διπλό ISBN;).

### 21.1 Δοκιμή

```bash
# Νέο βιβλίο → 201, με Location
curl -i -X POST http://localhost:8080/library/api/books \
     -H "Content-Type: application/json" \
     -d '{"isbn": "9781617294945", "title": "Spring in Action", "author": "Craig Walls", "year": 2022, "copies": 2}'
```

```
HTTP/1.1 201
Location: http://localhost:8080/library/api/books/7
Content-Type: application/json

{"id":7,"isbn":"9781617294945","title":"Spring in Action","author":"Craig Walls","year":2022,"copies":2,"available":2}
```

Δοκιμάστε και τα λάθη. Για το καθένα, προβλέψτε **πρώτα** τον κωδικό και μετά τρέξτε το:

| Τι στέλνετε                                                                    | Κωδικός |
|--------------------------------------------------------------------------------|---------|
| το ίδιο `POST` ξανά                                                            | **409** (διπλό ISBN) |
| `-d '{"isbn": "", "title": "", "copies": -1}'`                                 | **422**, με `fields` |
| `-d '{"isbn": '` (σπασμένο JSON)                                               | **400** |
| `-d '{"isbn": "1", "title": "T", "author": "A", "copies": "πολλά"}'`           | **400**, `fields.copies` |
| το σωστό `POST` **χωρίς** το `-H "Content-Type: application/json"`             | **415** |
| `-X PUT .../books/7` με όλα τα πεδία και `"copies": 5`                         | **200**, `copies: 5` |
| `-X PUT .../books/99` με σωστό body                                            | **404** |
| `-X DELETE .../books/7`                                                        | **204** |
| το ίδιο `DELETE` ξανά                                                          | **404** |
| `-X DELETE .../books/1` (έχει δανεισμένο αντίτυπο)                             | **409** |
| `-X PATCH .../books/2`                                                         | **405** |

Το δεύτερο `DELETE` δίνει **404**, αλλά η κατάσταση του server είναι η ίδια με μετά το πρώτο: το βιβλίο δεν
υπάρχει. Γι' αυτό το `DELETE` είναι **idempotent** ([ενότητα 4.1](#41-safe-και-idempotent)), παρόλο που ο κωδικός
αλλάζει.

> Χωρίς `-H "Content-Type: application/json"`, το curl με `-d` στέλνει
> `Content-Type: application/x-www-form-urlencoded`, σαν μια φόρμα HTML. Το `@Consumes(APPLICATION_JSON)` το
> απορρίπτει με **415**, πριν καν κληθεί η μέθοδος.

---

## 22. Δανεισμοί

**Αρχείο:** `src/main/java/gr/uniwa/ice/library/resource/LoanResource.java`

```java
package gr.uniwa.ice.library.resource;

import gr.uniwa.ice.library.error.ApiException;
import gr.uniwa.ice.library.model.Book;
import gr.uniwa.ice.library.model.Loan;
import gr.uniwa.ice.library.model.LoanRequest;
import gr.uniwa.ice.library.model.LoanUpdate;
import gr.uniwa.ice.library.repository.BookRepository;
import gr.uniwa.ice.library.repository.LoanRepository;
import jakarta.ws.rs.Consumes;
import jakarta.ws.rs.GET;
import jakarta.ws.rs.PATCH;
import jakarta.ws.rs.POST;
import jakarta.ws.rs.Path;
import jakarta.ws.rs.PathParam;
import jakarta.ws.rs.Produces;
import jakarta.ws.rs.core.Context;
import jakarta.ws.rs.core.MediaType;
import jakarta.ws.rs.core.Response;
import jakarta.ws.rs.core.UriInfo;
import java.net.URI;

@Path("/loans")                              // /api/loans
@Produces(MediaType.APPLICATION_JSON)
@Consumes(MediaType.APPLICATION_JSON)
public class LoanResource {

    public static final int MAX_ACTIVE_LOANS = 3;   // όριο βιβλίων ανά φοιτητή

    // GET /api/loans/7
    @GET
    @Path("/{id}")
    public Loan get(@PathParam("id") int id) {
        return findOr404(id);
    }

    // POST /api/loans  με  {"am": 21390001, "bookId": 3}  → 201 Created
    @POST
    public Response create(LoanRequest request, @Context UriInfo uriInfo) {
        // 1. Είναι πλήρες το request;
        if (request == null || request.am() == null || request.bookId() == null) {
            throw new ApiException(422, "Χρειάζονται τα πεδία am και bookId.");
        }

        // 2. Οι κανόνες της βιβλιοθήκης
        Book book = BookRepository.findById(request.bookId());
        if (book == null) {
            throw new ApiException(404, "Δεν υπάρχει βιβλίο με id " + request.bookId());
        }
        if (book.available() <= 0) {
            throw new ApiException(409, "Δεν υπάρχει διαθέσιμο αντίτυπο του «" + book.title() + "».");
        }
        if (LoanRepository.countActiveByStudent(request.am()) >= MAX_ACTIVE_LOANS) {
            throw new ApiException(409, "Ο φοιτητής έχει ήδη " + MAX_ACTIVE_LOANS + " βιβλία.");
        }

        // 3. Ο δανεισμός
        int id = LoanRepository.insert(request.am(), request.bookId());
        URI location = uriInfo.getAbsolutePathBuilder().path(String.valueOf(id)).build();
        return Response.created(location).entity(LoanRepository.findById(id)).build();
    }

    // PATCH /api/loans/7  με  {"returned": true}  → επιστροφή του βιβλίου
    @PATCH
    @Path("/{id}")
    public Loan update(@PathParam("id") int id, LoanUpdate update) {
        Loan loan = findOr404(id);
        if (update == null || !Boolean.TRUE.equals(update.returned())) {
            throw new ApiException(422, "Το μόνο που αλλάζει σε έναν δανεισμό είναι το {\"returned\": true}.");
        }
        if (loan.returnedAt() != null) {
            throw new ApiException(409, "Το βιβλίο έχει ήδη επιστραφεί.");
        }
        LoanRepository.markReturned(id);
        return LoanRepository.findById(id);
    }

    private Loan findOr404(int id) {
        Loan loan = LoanRepository.findById(id);
        if (loan == null) {
            throw new ApiException(404, "Δεν υπάρχει δανεισμός με id " + id);
        }
        return loan;
    }
}
```

- **`@PATCH`**: υπάρχει στο Jakarta REST από την έκδοση 2.1. Το body είναι **μόνο** ό,τι αλλάζει
  (`{"returned": true}`), όχι όλος ο δανεισμός όπως θα ήθελε ένα `PUT`.
- **Οι κανόνες της βιβλιοθήκης** (διαθέσιμο αντίτυπο, όριο 3 βιβλίων) είναι **εδώ**, στον server. Ένας πελάτης
  μπορεί να κρύψει το κουμπί «Δανεισμός» όταν δεν υπάρχουν αντίτυπα, αλλά αυτό είναι ευκολία για τον χρήστη, όχι
  έλεγχος: όποιος έχει curl στέλνει ό,τι θέλει.

Και ο υπο‑πόρος, σε **δική του** κλάση, γιατί το URL του ξεκινά αλλιώς:

**Αρχείο:** `src/main/java/gr/uniwa/ice/library/resource/StudentLoansResource.java`

```java
package gr.uniwa.ice.library.resource;

import gr.uniwa.ice.library.model.Loan;
import gr.uniwa.ice.library.repository.LoanRepository;
import jakarta.ws.rs.GET;
import jakarta.ws.rs.Path;
import jakarta.ws.rs.PathParam;
import jakarta.ws.rs.Produces;
import jakarta.ws.rs.QueryParam;
import jakarta.ws.rs.core.MediaType;
import java.util.List;

// Υπο-πόρος: οι δανεισμοί ΕΝΟΣ φοιτητή. Η βιβλιοθήκη δεν έχει πίνακα φοιτητών: ξέρει μόνο τον ΑΜ.
@Path("/students/{am}/loans")
@Produces(MediaType.APPLICATION_JSON)
public class StudentLoansResource {

    // GET /api/students/21390001/loans           → όλοι οι δανεισμοί
    // GET /api/students/21390001/loans?active=true → μόνο όσοι δεν έχουν επιστραφεί
    @GET
    public List<Loan> list(@PathParam("am") int am, @QueryParam("active") boolean active) {
        return LoanRepository.findByStudent(am, active);
    }
}
```

Το `{am}` είναι στο `@Path` της **κλάσης**, και το διαβάζει η μέθοδος με `@PathParam("am")`. Το
`@QueryParam("active") boolean active` είναι `false` όταν το `?active` λείπει.

### 22.1 Δοκιμή

```bash
# Οι δανεισμοί του 21390001: ένας κανονικός, ένας εκπρόθεσμος, ένας επιστραμμένος
curl -i http://localhost:8080/library/api/students/21390001/loans
curl -i "http://localhost:8080/library/api/students/21390001/loans?active=true"

# Έχει ήδη 2 βιβλία. Τρίτο → 201, με Location. Τέταρτο → 409.
curl -i -X POST http://localhost:8080/library/api/loans \
     -H "Content-Type: application/json" -d '{"am": 21390001, "bookId": 2}'
curl -i -X POST http://localhost:8080/library/api/loans \
     -H "Content-Type: application/json" -d '{"am": 21390001, "bookId": 3}'

# Επιστροφή του δανεισμού 1 → 200, με returnedAt. Δεύτερη φορά → 409.
curl -i -X PATCH http://localhost:8080/library/api/loans/1 \
     -H "Content-Type: application/json" -d '{"returned": true}'
```

Δοκιμάστε επίσης: δανεισμό του `Clean Code` (`bookId` 6, όλα τα αντίτυπα δανεισμένα) → **409**, βιβλίο που δεν
υπάρχει → **404**, body `{}` → **422**, `PATCH` με `{"returned": false}` → **422**.

Θέλετε να ξαναρχίσετε από την αρχή; Τρέξτε ξανά το script της [ενότητας 14](#14-η-βάση-library) μετά από ένα
`DROP DATABASE library;`.

---

## 23. Το API ολοκληρωμένο

Η library είναι πλέον ένα πλήρες REST API. Ας δούμε τι κάνει το Jersey για εμάς σε ένα `POST /api/loans`:

```mermaid
sequenceDiagram
    participant C as Client (curl)
    participant T as Tomcat
    participant J as Jersey (ServletContainer)
    participant R as LoanResource
    participant M as ApiExceptionMapper

    C->>T: POST /library/api/loans<br/>Content-Type: application/json<br/>{"am":21390001,"bookId":6}
    T->>J: /library → εφαρμογή library, /api/* → Jersey
    J->>J: /loans + POST → LoanResource.create<br/>Content-Type ταιριάζει με @Consumes#59;
    J->>J: Jackson: JSON → LoanRequest
    J->>R: create(request, uriInfo)
    R-->>J: throw ApiException(409, "Δεν υπάρχει διαθέσιμο αντίτυπο...")
    J->>M: toResponse(exception)
    M-->>J: Response 409 + ApiError
    J->>J: Jackson: ApiError → JSON
    J-->>C: 409 {"status":409,"error":"Δεν υπάρχει διαθέσιμο αντίτυπο του «Clean Code»."}
```

Εμείς γράψαμε μόνο το `LoanResource` και τον mapper. Την επιλογή μεθόδου με βάση URL, μέθοδο HTTP και
`Content-Type`, και τη μετατροπή από και προς JSON, τις κάνει το Jersey.

Το επόμενο βήμα: να το χρησιμοποιήσει μια **άλλη** εφαρμογή.

---

# Μέρος Β: Το studentlab καλεί τη βιβλιοθήκη

Τώρα η library είναι ένα σύστημα που «υπάρχει ήδη», και εμείς είμαστε οι **πελάτες** του. Συνεχίζουμε το studentlab
από εκεί που το αφήσαμε στο τέλος του [lab-sessions-auth](lab-sessions-auth.md): φοιτητές, μαθήματα, login.

## 24. Η αφετηρία και το σχέδιο

> **Κώδικας εκκίνησης:** **[studentlab-auth.zip](studentlab-auth.zip)**. Είναι το studentlab όπως είναι στο **τέλος
> του lab-sessions-auth** (ενότητα 22): φοιτητές, μαθήματα, χρήστες, login, ρόλοι.
>
> 1. Αποσυμπιέστε το zip σε έναν φάκελο της επιλογής σας, **χωριστό** από το project `library`.
> 2. Στο NetBeans: **File → Open Project…** → `studentlab`. Μπορείτε να έχετε ανοιχτά **και τα δύο** projects.
> 3. Χρειάζεστε τη βάση `studentlab` του lab-db με τον πίνακα `users` του
>    [lab-sessions-auth](lab-sessions-auth.md#11-ο-πίνακας-users).
> 4. **Run** το `library` και μετά **Run** το `studentlab`. Τα δύο projects γίνονται deploy στον **ίδιο** Tomcat,
>    και τρέχουν μαζί: <http://localhost:8080/library/api/books> και <http://localhost:8080/studentlab/>.
>
> Αν έχετε δικό σας studentlab από το lab-sessions-auth, συνεχίστε από αυτό.

Η σελίδα του φοιτητή (`/students/21390001`) θα αποκτήσει μια ενότητα **«Βιβλιοθήκη»**, με όλους τους τρόπους της
[ενότητας 12](#12-πώς-καλεί-μια-εφαρμογή-ένα-web-service):

| Τι                                          | Ποιος καλεί το API             | Κλήση                                       |
|---------------------------------------------|--------------------------------|---------------------------------------------|
| πίνακας με τα βιβλία που έχει δανειστεί     | ο **server** (Java), πριν από τη JSP | `GET /students/{am}/loans?active=true`  |
| κουμπί «Επιστροφή» σε κάθε γραμμή           | ο **server**, μετά από POST της φόρμας | `PATCH /loans/{id}`                   |
| λίστα βιβλίων για νέο δανεισμό              | ο **browser** (JavaScript, `fetch`) | `GET /books`                             |
| κουμπί «Δανεισμός»                          | ο **server**, μετά από POST της φόρμας | `POST /loans`                          |

Γιατί οι αλλαγές (δανεισμός, επιστροφή) περνούν από τον server μας και δεν τις κάνει η JavaScript απευθείας στη
library; Γιατί ο server μας **ξέρει** ποιος είναι συνδεδεμένος (session) και ποιοι φοιτητές υπάρχουν (βάση). Και, στην
[ενότητα 32](#32-επέκταση-api-key), γιατί μόνο ο server θα έχει το **κλειδί** του API.

Νέα και αλλαγμένα αρχεία:

```
studentlab/
├── pom.xml                                         + Jackson
└── src/main/
    ├── java/gr/uniwa/ice/studentlab/
    │   ├── library/                                ΝΕΟ πακέτο: ό,τι μιλά με τη βιβλιοθήκη
    │   │   ├── Loan.java                           ΝΕΟ   ένας δανεισμός, όπως έρχεται από το API
    │   │   ├── LibraryClient.java                  ΝΕΟ   οι κλήσεις HTTP
    │   │   └── LibraryException.java               ΝΕΟ   «η βιβλιοθήκη είπε όχι» / «δεν απαντά»
    │   └── controller/
    │       ├── StudentViewController.java          ΑΛΛΑΖΕΙ: φέρνει και τους δανεισμούς
    │       ├── BorrowController.java               ΝΕΟ   POST /students/borrow
    │       └── ReturnController.java               ΝΕΟ   POST /students/return
    └── webapp/
        ├── META-INF/context.xml                    + η διεύθυνση του API
        └── WEB-INF/views/
            └── student-view.jsp                    + ενότητα «Βιβλιοθήκη»
```

Οι controllers δεν ξέρουν ότι από πίσω υπάρχει HTTP: καλούν τον `LibraryClient` όπως καλούν ένα repository.

---

## 25. pom.xml και context.xml

Στο `pom.xml` του studentlab, μέσα στο `<dependencies>`, προσθέστε τον Jackson. Εδώ **δεν** υπάρχει Jersey για να
τον φέρει, οπότε τον δηλώνουμε μόνοι μας:

**Αρχείο:** `pom.xml` (προσθήκη)

```xml
    <!-- Jackson: JSON ⇄ αντικείμενα Java, για τις απαντήσεις του REST API της βιβλιοθήκης -->
    <dependency>
      <groupId>com.fasterxml.jackson.core</groupId>
      <artifactId>jackson-databind</artifactId>
      <version>2.19.1</version>
    </dependency>
    <dependency>
      <groupId>com.fasterxml.jackson.datatype</groupId>
      <artifactId>jackson-datatype-jsr310</artifactId>
      <version>2.19.1</version>
    </dependency>
```

Για το HTTP **δεν** χρειάζεται τίποτα: ο `java.net.http.HttpClient` είναι μέρος της Java από την έκδοση 11.

Στο `context.xml`, μετά τα στοιχεία της βάσης:

**Αρχείο:** `src/main/webapp/META-INF/context.xml` (προσθήκη)

```xml
    <!-- Πού είναι το REST API της βιβλιοθήκης (lab-rest) -->
    <Environment name="LIBRARY_URL" value="http://localhost:8080/library/api"
                 type="java.lang.String" override="false"/>
```

Η διεύθυνση ενός εξωτερικού συστήματος είναι **ρύθμιση**, όπως το URL της βάσης: αλλάζει από υπολογιστή σε
υπολογιστή (ο Tomcat σας μπορεί να είναι σε άλλη θύρα) και από περιβάλλον σε περιβάλλον (δοκιμαστική και πραγματική
βιβλιοθήκη). Δεν τη γράφουμε στον κώδικα.

---

## 26. Η κλάση Loan του studentlab

Το studentlab χρειάζεται μια κλάση για να «υποδεχτεί» το JSON ενός δανεισμού. **Δεν** αντιγράφουμε το record `Loan`
της library: τα δύο συστήματα μοιράζονται μόνο το **συμβόλαιο**, δηλαδή τη μορφή του JSON, και όχι κώδικα. Κάθε
πλευρά έχει τη δική της κλάση, με όσα πεδία **εκείνη** χρειάζεται.

**Αρχείο:** `src/main/java/gr/uniwa/ice/studentlab/library/Loan.java`

```java
package gr.uniwa.ice.studentlab.library;

import com.fasterxml.jackson.annotation.JsonIgnoreProperties;
import java.time.LocalDate;
import java.time.format.DateTimeFormatter;

/**
 * Ένας δανεισμός, όπως τον στέλνει το API της βιβλιοθήκης.
 *
 * Κρατάμε μόνο τα πεδία που χρειαζόμαστε· τα υπόλοιπα του JSON (π.χ. loanedAt)
 * τα αγνοούμε, ώστε ένα νέο πεδίο στο API να μη "σπάει" την εφαρμογή μας.
 *
 * Κλάση με getters/setters και όχι record: το EL του Tomcat 10.1 βρίσκει τα
 * ${loan.bookTitle} μόνο μέσω getBookTitle(). (Ο Tomcat 11 διαβάζει και records.)
 */
@JsonIgnoreProperties(ignoreUnknown = true)
public class Loan {

    private static final DateTimeFormatter DATE = DateTimeFormatter.ofPattern("dd/MM/yyyy");

    private int id;
    private int bookId;
    private String bookTitle;
    private LocalDate dueAt;
    private boolean overdue;

    // Ο Jackson φτιάχνει το αντικείμενο με τον κενό constructor και μετά καλεί τους setters
    public Loan() {
    }

    public int getId() { return id; }
    public void setId(int id) { this.id = id; }

    public int getBookId() { return bookId; }
    public void setBookId(int bookId) { this.bookId = bookId; }

    public String getBookTitle() { return bookTitle; }
    public void setBookTitle(String bookTitle) { this.bookTitle = bookTitle; }

    public LocalDate getDueAt() { return dueAt; }
    public void setDueAt(LocalDate dueAt) { this.dueAt = dueAt; }

    public boolean isOverdue() { return overdue; }
    public void setOverdue(boolean overdue) { this.overdue = overdue; }

    // Για τη σελίδα: ${loan.dueAtText} → "25/12/2026"
    public String getDueAtText() {
        return dueAt == null ? "" : dueAt.format(DATE);
    }
}
```

- **`@JsonIgnoreProperties(ignoreUnknown = true)`**: το JSON έχει και `am`, `loanedAt`, `returnedAt`, που δεν τα
  χρειαζόμαστε. Χωρίς αυτό, ο Jackson θα πετούσε `UnrecognizedPropertyException` για το πρώτο άγνωστο πεδίο. Με
  αυτό, αν αύριο η library προσθέσει ένα πεδίο στο JSON, η εφαρμογή μας συνεχίζει να δουλεύει. Ένας πελάτης πρέπει
  να είναι **ανεκτικός** σε ό,τι δεν καταλαβαίνει.
- **Κλάση με getters και setters**, όχι record. Ο Jackson θα δούλευε και με record. Η **JSP** όμως όχι: το EL του
  Tomcat 10.1 βρίσκει το `${loan.bookTitle}` ψάχνοντας μια μέθοδο `getBookTitle()`, ενώ ένα record έχει
  `bookTitle()`. Με record, η σελίδα θα έσκαγε με `PropertyNotFoundException: Property [bookTitle] not found`. (Ο
  Tomcat 11, με EL 6.0, διαβάζει και records.)
- **`getDueAtText()`**: δεν αντιστοιχεί σε πεδίο. Το EL τη βλέπει ως ιδιότητα `dueAtText`, και η JSP δείχνει
  `25/12/2026` αντί για `2026-12-25`. (Το `<fmt:formatDate>` δουλεύει μόνο με το παλιό `java.util.Date`, όχι με
  `LocalDate`.)

---

## 27. Ο LibraryClient

Όλες οι κλήσεις προς τη βιβλιοθήκη σε **μία** κλάση. Πρώτα το exception της:

**Αρχείο:** `src/main/java/gr/uniwa/ice/studentlab/library/LibraryException.java`

```java
package gr.uniwa.ice.studentlab.library;

/**
 * Κάτι δεν πήγε καλά με τη βιβλιοθήκη: είτε απάντησε με λάθος (status 4xx/5xx)
 * είτε δεν απάντησε καθόλου (status 0).
 */
public class LibraryException extends RuntimeException {

    private final int status;

    public LibraryException(int status, String message) {
        super(message);
        this.status = status;
    }

    public LibraryException(String message, Throwable cause) {
        super(message, cause);
        this.status = 0;
    }

    public int getStatus() {
        return status;
    }
}
```

**Αρχείο:** `src/main/java/gr/uniwa/ice/studentlab/library/LibraryClient.java`

```java
package gr.uniwa.ice.studentlab.library;

import com.fasterxml.jackson.core.type.TypeReference;
import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.datatype.jsr310.JavaTimeModule;
import java.io.IOException;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.time.Duration;
import java.util.List;
import java.util.Map;
import javax.naming.Context;
import javax.naming.InitialContext;
import javax.naming.NamingException;

/**
 * Ο "πελάτης" του REST API της βιβλιοθήκης.
 * Ο ρόλος του μοιάζει με των repositories: οι controllers ζητούν δεδομένα
 * και δεν ξέρουν αν ήρθαν από SQL ή από HTTP.
 */
public class LibraryClient {

    // Ένας HttpClient και ένας ObjectMapper για όλη την εφαρμογή: είναι thread-safe
    // και κρατούν εσωτερικά πράγματα (συνδέσεις, cache) που αξίζει να ξαναχρησιμοποιούνται.
    private static final HttpClient HTTP = HttpClient.newBuilder()
            .connectTimeout(Duration.ofSeconds(2))      // αν δεν συνδεθεί σε 2", παραιτείται
            .build();

    private static final ObjectMapper JSON = new ObjectMapper()
            .registerModule(new JavaTimeModule());      // για τα LocalDate ("2026-12-25")

    // GET /students/{am}/loans?active=true → οι ενεργοί δανεισμοί του φοιτητή
    public static List<Loan> activeLoans(int am) {
        HttpRequest request = newRequest("/students/" + am + "/loans?active=true")
                .GET()
                .build();
        String body = send(request);
        try {
            return JSON.readValue(body, new TypeReference<List<Loan>>() { });
        } catch (IOException e) {
            throw new LibraryException("Η βιβλιοθήκη έστειλε απάντηση που δεν καταλαβαίνουμε.", e);
        }
    }

    // POST /loans {"am": ..., "bookId": ...} → ο νέος δανεισμός
    public static Loan borrow(int am, int bookId) {
        String json = toJson(Map.of("am", am, "bookId", bookId));
        HttpRequest request = newRequest("/loans")
                .header("Content-Type", "application/json")
                .POST(HttpRequest.BodyPublishers.ofString(json))
                .build();
        return toLoan(send(request));
    }

    // PATCH /loans/{id} {"returned": true} → ο δανεισμός, επιστραμμένος
    public static Loan returnLoan(int loanId) {
        String json = toJson(Map.of("returned", true));
        HttpRequest request = newRequest("/loans/" + loanId)
                .header("Content-Type", "application/json")
                .method("PATCH", HttpRequest.BodyPublishers.ofString(json))
                .build();
        return toLoan(send(request));
    }

    // Η διεύθυνση του API, από το context.xml. Τη χρειάζεται και η JSP για το fetch.
    public static String baseUrl() {
        return getContextVariable("LIBRARY_URL");
    }

    // ---------------------------------------------------------------------

    // Κοινό ξεκίνημα για κάθε request: URL, Accept και timeout για όλη την απάντηση
    private static HttpRequest.Builder newRequest(String path) {
        return HttpRequest.newBuilder(URI.create(baseUrl() + path))
                .header("Accept", "application/json")
                .timeout(Duration.ofSeconds(5));
    }

    // Στέλνει το request και επιστρέφει το body. Για κάθε πρόβλημα πετάει LibraryException.
    private static String send(HttpRequest request) {
        HttpResponse<String> response;
        try {
            response = HTTP.send(request, HttpResponse.BodyHandlers.ofString());
        } catch (IOException e) {
            // ο server δεν τρέχει, λάθος port, timeout, ...
            throw new LibraryException("Η βιβλιοθήκη δεν είναι διαθέσιμη αυτή τη στιγμή.", e);
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
            throw new LibraryException("Διακόπηκε η επικοινωνία με τη βιβλιοθήκη.", e);
        }

        int status = response.statusCode();
        if (status >= 400) {
            // Το API στέλνει τα λάθη ως {"status": 409, "error": "..."}: κρατάμε το μήνυμα
            throw new LibraryException(status, errorMessage(response.body(), status));
        }
        return response.body();
    }

    private static String errorMessage(String body, int status) {
        try {
            JsonNode node = JSON.readTree(body);
            if (node.hasNonNull("error")) {
                return node.get("error").asText();
            }
        } catch (IOException e) {
            // δεν ήταν JSON (π.χ. σελίδα λάθους του Tomcat): πέφτουμε στο γενικό μήνυμα
        }
        return "Η βιβλιοθήκη απάντησε με κωδικό " + status + ".";
    }

    private static Loan toLoan(String body) {
        try {
            return JSON.readValue(body, Loan.class);
        } catch (IOException e) {
            throw new LibraryException("Η βιβλιοθήκη έστειλε απάντηση που δεν καταλαβαίνουμε.", e);
        }
    }

    private static String toJson(Object value) {
        try {
            return JSON.writeValueAsString(value);
        } catch (IOException e) {
            throw new IllegalStateException(e);   // δεν συμβαίνει για ένα απλό Map
        }
    }

    // Όπως στο DatabaseConnection: μια τιμή <Environment> του context.xml
    private static String getContextVariable(String name) {
        try {
            Context env = (Context) new InitialContext().lookup("java:comp/env");
            return (String) env.lookup(name);
        } catch (NamingException e) {
            throw new IllegalStateException("Δεν βρέθηκε η ρύθμιση " + name + " στο context.xml", e);
        }
    }
}
```

Τα βήματα μιας κλήσης, π.χ. της `borrow`:

1. **Το body**: ένα `Map` γίνεται JSON με τον `ObjectMapper` ([ενότητα 9.4](#94-ο-objectmapper)):
   `{"am":21390001,"bookId":2}`.
2. **Το request**: `HttpRequest.newBuilder(URI)`, με headers, μέθοδο και body. Το `newRequest` βάζει ό,τι είναι
   κοινό σε όλα τα requests. Για `PATCH` δεν υπάρχει έτοιμη μέθοδος όπως `.POST(...)`, οπότε γράφουμε
   `.method("PATCH", ...)`.
3. **Η αποστολή**: `HTTP.send(request, BodyHandlers.ofString())`. Είναι **σύγχρονη**: το thread του Tomcat περιμένει
   την απάντηση, όπως περιμένει και ένα `executeQuery()`.
4. **Ο κωδικός**: με **4xx/5xx** διαβάζουμε το `error` από το JSON του λάθους ([ενότητα 19](#19-λάθη-σε-json)) και
   πετάμε `LibraryException` με το μήνυμα της βιβλιοθήκης. Αν η απάντηση δεν είναι JSON (π.χ. η σελίδα 404 του
   Tomcat, όταν η library δεν είναι deployed), δίνουμε ένα γενικό μήνυμα με τον κωδικό.
5. **Το αποτέλεσμα**: JSON → `Loan`. Για μια **λίστα** χρειάζεται `new TypeReference<List<Loan>>() { }`, γιατί ένα
   `List.class` δεν λέει στον Jackson τι περιέχει η λίστα.

Δύο πράγματα που θέλουν προσοχή σε **κάθε** κλήση προς ένα άλλο σύστημα:

- **Timeouts.** Αν η βιβλιοθήκη «κολλήσει», η σελίδα μας δεν πρέπει να κολλήσει μαζί της. Το `connectTimeout(2")`
  ορίζει πόσο περιμένουμε για να **συνδεθούμε**· το `timeout(5")` του request, πόσο περιμένουμε για όλη την
  **απάντηση**. Χωρίς αυτά, ένα request μπορεί να περιμένει για πάντα.
- **Ένας `HttpClient` για όλη την εφαρμογή** (`static final`). Κρατά ανοιχτές συνδέσεις και τις ξαναχρησιμοποιεί,
  όπως ένα connection pool. Ένας νέος σε κάθε κλήση θα άνοιγε κάθε φορά νέα σύνδεση TCP.

> Η Java έχει και έναν δεύτερο τρόπο: τον **Jakarta REST Client** (`ClientBuilder.newClient().target(...)`), που με
> το Jersey ως υλοποίηση κάνει και τη μετατροπή JSON αυτόματα. Εδώ προτιμήσαμε τον `HttpClient` της Java, που δεν
> θέλει καμία βιβλιοθήκη και δείχνει καθαρά τι στέλνεται.

---

## 28. Η σελίδα του φοιτητή

### 28.1 Ο controller

Στον `StudentViewController`, η `showPage` φέρνει πλέον και τους δανεισμούς. Προσθέστε τα imports:

```java
import gr.uniwa.ice.studentlab.library.LibraryClient;
import gr.uniwa.ice.studentlab.library.LibraryException;
import jakarta.servlet.http.HttpSession;
```

και αλλάξτε την `showPage`:

**Αρχείο:** `src/main/java/gr/uniwa/ice/studentlab/controller/StudentViewController.java` (η `showPage`)

```java
    // Βάζει στο request ό,τι χρειάζεται η JSP και κάνει forward
    private void showPage(HttpServletRequest request, HttpServletResponse response, Student student)
            throws ServletException, IOException {

        request.setAttribute("student", student);
        request.setAttribute("enrollments", EnrollmentRepository.findByStudent(student));
        request.setAttribute("average", EnrollmentRepository.averageGrade(student.getAm()));
        request.setAttribute("courses", CourseRepository.findAll());   // για το <select> της εγγραφής

        // Οι δανεισμοί έρχονται από άλλη εφαρμογή, μέσω HTTP. Αν η βιβλιοθήκη δεν απαντά,
        // η σελίδα του φοιτητή πρέπει να ανοίγει κανονικά, με ένα μήνυμα στη θέση του πίνακα.
        try {
            request.setAttribute("loans", LibraryClient.activeLoans(student.getAm()));
        } catch (LibraryException e) {
            request.setAttribute("libraryError", e.getMessage());
        }
        request.setAttribute("libraryUrl", LibraryClient.baseUrl());   // για το fetch της JSP

        // Flash μήνυμα: το έβαλε ένας controller πριν από το redirect. Το δείχνουμε μία φορά.
        HttpSession session = request.getSession(false);
        if (session != null) {
            request.setAttribute("flash", session.getAttribute("flash"));
            session.removeAttribute("flash");
        }
        request.getRequestDispatcher("/WEB-INF/views/student-view.jsp").forward(request, response);
    }
```

Το σημαντικό είναι το **`try`/`catch`**. Η βιβλιοθήκη είναι ένα **άλλο** σύστημα, που μπορεί να είναι κάτω την ώρα
που η δική μας εφαρμογή δουλεύει. Αν αφήναμε το `LibraryException` να φύγει, η σελίδα του φοιτητή θα έδινε **500**
επειδή δεν απαντά η βιβλιοθήκη, ενώ τα μαθήματα και οι βαθμοί του είναι στη δική μας βάση. Έτσι, η σελίδα ανοίγει
κανονικά, και στη θέση του πίνακα εμφανίζεται ένα μήνυμα.

Το `flash` το χρειαζόμαστε στην [ενότητα 29](#29-δανεισμός-και-επιστροφή).

### 28.2 Η JSP

Στο `student-view.jsp`, κάτω από το Email, για το μήνυμα του flash:

**Αρχείο:** `src/main/webapp/WEB-INF/views/student-view.jsp` (προσθήκη, μετά το `<p>Email: ...</p>`)

```jsp
<c:if test="${not empty flash}">
    <p><strong><c:out value="${flash}"/></strong></p>
</c:if>
```

και πριν από το τελευταίο link «Λίστα φοιτητών», ο πίνακας των δανεισμών:

**Αρχείο:** `src/main/webapp/WEB-INF/views/student-view.jsp` (προσθήκη, πριν από το link «Λίστα φοιτητών»)

```jsp
<h2>Βιβλιοθήκη</h2>
<%-- Τα δεδομένα αυτού του πίνακα τα έφερε ο SERVER (LibraryClient), πριν φτιαχτεί η σελίδα --%>
<c:choose>
    <c:when test="${not empty libraryError}">
        <p><c:out value="${libraryError}"/></p>
    </c:when>
    <c:when test="${empty loans}">
        <p>Δεν έχει δανειστεί κανένα βιβλίο.</p>
    </c:when>
    <c:otherwise>
        <table border="1">
            <tr>
                <th>Βιβλίο</th>
                <th>Επιστροφή έως</th>
                <th></th>
            </tr>
            <c:forEach var="loan" items="${loans}">
                <tr>
                    <td><c:out value="${loan.bookTitle}"/></td>
                    <td style="${loan.overdue ? 'color: red' : ''}">
                        <c:out value="${loan.dueAtText}"/>
                        <c:if test="${loan.overdue}">(εκπρόθεσμο)</c:if>
                    </td>
                    <td>
                        <form method="post" action="${pageContext.request.contextPath}/students/return"
                              style="display: inline">
                            <input type="hidden" name="am" value="${student.am}">
                            <input type="hidden" name="loanId" value="${loan.id}">
                            <button type="submit">Επιστροφή</button>
                        </form>
                    </td>
                </tr>
            </c:forEach>
        </table>
    </c:otherwise>
</c:choose>
```

Ανοίξτε τη σελίδα του `21390001`: δύο βιβλία, το ένα με κόκκινη ημερομηνία και «(εκπρόθεσμο)». Αυτό το «εκπρόθεσμο»
δεν το υπολόγισε το studentlab: ήρθε έτοιμο στο JSON (`"overdue": true`).

Τι έγινε, βήμα‑βήμα:

```mermaid
sequenceDiagram
    participant B as Browser
    participant S as studentlab<br/>StudentViewController
    participant DB as MySQL studentlab
    participant L as library API

    B->>S: GET /studentlab/students/21390001
    S->>DB: SELECT φοιτητή, εγγραφές, μαθήματα
    DB-->>S: γραμμές
    S->>L: GET /library/api/students/21390001/loans?active=true
    L-->>S: 200 [{"id":1,"bookTitle":"Effective Java",...}, ...]
    S->>S: Jackson: JSON → List<Loan><br/>forward στη student-view.jsp
    S-->>B: HTML, με τον πίνακα ήδη μέσα
```

Ο browser **δεν** ξέρει ότι υπάρχει βιβλιοθήκη: πήρε ένα HTML, όπως πάντα. Δείτε το με **F12 → Network**: ένα
request, στο `/studentlab/students/21390001`.

---

## 29. Δανεισμός και επιστροφή

Δύο controllers που παίρνουν ένα POST από φόρμα, καλούν το API, και κάνουν **redirect** πίσω στη σελίδα του φοιτητή
(**Post/Redirect/Get**, όπως στο [lab-form](lab-form.md)).

**Αρχείο:** `src/main/java/gr/uniwa/ice/studentlab/controller/BorrowController.java`

```java
package gr.uniwa.ice.studentlab.controller;

import gr.uniwa.ice.studentlab.library.LibraryClient;
import gr.uniwa.ice.studentlab.library.LibraryException;
import gr.uniwa.ice.studentlab.library.Loan;
import gr.uniwa.ice.studentlab.model.Student;
import gr.uniwa.ice.studentlab.repository.StudentRepository;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.HttpServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import java.io.IOException;

// POST /students/borrow (am, bookId) → POST /loans στο API της βιβλιοθήκης
@WebServlet("/students/borrow")
public class BorrowController extends HttpServlet {

    @Override
    protected void doPost(HttpServletRequest request, HttpServletResponse response)
            throws IOException {

        // 1. Ο φοιτητής πρέπει να υπάρχει σε ΕΜΑΣ: η βιβλιοθήκη δεν ξέρει ποιοι ΑΜ είναι έγκυροι
        Student student = findStudent(request.getParameter("am"));
        if (student == null) {
            response.sendError(HttpServletResponse.SC_NOT_FOUND, "Δεν βρέθηκε ο φοιτητής.");
            return;
        }

        // 2. Το βιβλίο: αν δεν διάλεξε τίποτα, δεν ενοχλούμε καν τη βιβλιοθήκη
        String message;
        Integer bookId = parseIntOrNull(request.getParameter("bookId"));
        if (bookId == null) {
            message = "Διαλέξτε ένα βιβλίο από τη λίστα.";
        } else {
            // 3. Η κλήση στο API. Τα λάθη του (404, 409, ...) γίνονται μήνυμα για τον χρήστη.
            try {
                Loan loan = LibraryClient.borrow(student.getAm(), bookId);
                message = "Δανείστηκε το «" + loan.getBookTitle() + "» μέχρι "
                        + loan.getDueAtText() + ".";
            } catch (LibraryException e) {
                message = "Ο δανεισμός δεν έγινε: " + e.getMessage();
            }
        }

        // 4. Post/Redirect/Get, με το μήνυμα στο session ("flash")
        request.getSession().setAttribute("flash", message);
        response.sendRedirect(request.getContextPath() + "/students/" + student.getAm());
    }

    private Student findStudent(String amText) {
        Integer am = parseIntOrNull(amText);
        return (am == null) ? null : StudentRepository.findByAm(am);
    }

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

**Αρχείο:** `src/main/java/gr/uniwa/ice/studentlab/controller/ReturnController.java`

```java
package gr.uniwa.ice.studentlab.controller;

import gr.uniwa.ice.studentlab.library.LibraryClient;
import gr.uniwa.ice.studentlab.library.LibraryException;
import gr.uniwa.ice.studentlab.library.Loan;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.HttpServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import java.io.IOException;

// POST /students/return (am, loanId) → PATCH /loans/{loanId} στο API της βιβλιοθήκης
@WebServlet("/students/return")
public class ReturnController extends HttpServlet {

    @Override
    protected void doPost(HttpServletRequest request, HttpServletResponse response)
            throws IOException {

        Integer am = parseIntOrNull(request.getParameter("am"));
        Integer loanId = parseIntOrNull(request.getParameter("loanId"));
        if (am == null || loanId == null) {
            response.sendError(HttpServletResponse.SC_BAD_REQUEST, "Λείπουν στοιχεία.");
            return;
        }

        String message;
        try {
            Loan loan = LibraryClient.returnLoan(loanId);
            message = "Επιστράφηκε το «" + loan.getBookTitle() + "».";
        } catch (LibraryException e) {
            message = "Η επιστροφή δεν έγινε: " + e.getMessage();
        }

        request.getSession().setAttribute("flash", message);
        response.sendRedirect(request.getContextPath() + "/students/" + am);
    }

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

- **Ο έλεγχος «υπάρχει ο φοιτητής;» γίνεται εδώ.** Η βιβλιοθήκη δεν έχει φοιτητές: θα δεχόταν δανεισμό για τον ΑΜ
  `99999999`. Κάθε σύστημα ελέγχει **ό,τι ξέρει**: εμείς τους φοιτητές, η βιβλιοθήκη τα αντίτυπα και το όριο των 3.
- **Τα λάθη της βιβλιοθήκης γίνονται μήνυμα για τον χρήστη.** Το «Ο φοιτητής έχει ήδη 3 βιβλία.» ήρθε από το JSON
  του **409**. Το studentlab δεν ξέρει τον κανόνα των 3 βιβλίων, και δεν χρειάζεται να τον ξέρει.
- **Flash μήνυμα.** Μετά το redirect, ο browser κάνει **νέο** request, οπότε ένα request attribute θα είχε χαθεί
  ([lab-sessions-auth, ενότητα 4](lab-sessions-auth.md#4-request-session-application-πόσο-ζει-ένα-attribute)). Το
  μήνυμα μπαίνει στο **session**, και η `showPage` το μεταφέρει στο request και το **σβήνει** από το session: έτσι
  εμφανίζεται **μία** φορά, και ένα refresh δεν το ξαναδείχνει.
- **Τα URLs `/students/borrow` και `/students/return`** είναι ακριβή mappings, όπως το `/students/delete`, οπότε
  προηγούνται του `/students/*` του `StudentViewController`. Είναι και πίσω από το `AuthenticationFilter` (`/*`):
  χωρίς login, redirect στο `/login`.

Η φόρμα «Επιστροφή» μπήκε ήδη στον πίνακα της 28.2. Η φόρμα «Δανεισμός» θέλει τη λίστα των βιβλίων: είναι η
επόμενη ενότητα.

---

## 30. Η λίστα των βιβλίων με fetch

Για τον δανεισμό χρειαζόμαστε ένα `<select>` με τα βιβλία. Αυτή τη φορά δεν το γεμίζει ο server: η σελίδα έρχεται με
ένα **άδειο** `<select>`, και ο **browser** φέρνει τα βιβλία από τη library με JavaScript, αφού φορτώσει η σελίδα.

Στο `student-view.jsp`, αμέσως μετά τον πίνακα της 28.2 (πριν από το link «Λίστα φοιτητών»):

**Αρχείο:** `src/main/webapp/WEB-INF/views/student-view.jsp` (προσθήκη)

```jsp
<h3>Νέος δανεισμός</h3>
<%-- Τη λίστα των βιβλίων τη φέρνει ο BROWSER, με fetch, αφού φορτωθεί η σελίδα --%>
<form method="post" action="${pageContext.request.contextPath}/students/borrow">
    <input type="hidden" name="am" value="${student.am}">
    <label for="bookId">Βιβλίο:</label>
    <select id="bookId" name="bookId" data-api="<c:out value='${libraryUrl}'/>" disabled>
        <option value="">Φόρτωση βιβλίων…</option>
    </select>
    <button type="submit">Δανεισμός</button>
</form>

<script>
    // ΠΡΟΣΟΧΗ: μέσα σε JSP δεν γράφουμε JavaScript template literals με \${...}:
    // το EL στον server το διαβάζει πρώτο. Γι' αυτό ενώνουμε strings με +.
    // (Αν το θέλετε οπωσδήποτε, γράψτε \${...}: η ανάποδη κάθετος το "προστατεύει".)
    const select = document.getElementById('bookId');

    fetch(select.dataset.api + '/books', { headers: { 'Accept': 'application/json' } })
        .then(response => {
            if (!response.ok) {
                throw new Error('HTTP ' + response.status);
            }
            return response.json();                 // JSON → πίνακας αντικειμένων JavaScript
        })
        .then(books => {
            select.replaceChildren(new Option('-- επιλέξτε --', ''));
            for (const book of books) {
                const text = book.title + ' (' + book.author + ') · διαθέσιμα: ' + book.available;
                const option = new Option(text, book.id);  // textContent, όχι innerHTML: όχι XSS
                option.disabled = book.available === 0;
                select.add(option);
            }
            select.disabled = false;
        })
        .catch(error => {
            console.error(error);
            select.replaceChildren(new Option('Η βιβλιοθήκη δεν είναι διαθέσιμη', ''));
        });
</script>
```

- **Πού βρίσκει τη διεύθυνση του API η JavaScript;** Από το `data-api` του `<select>`, που το γράφει η JSP από το
  `libraryUrl` (28.1), άρα από το `context.xml`. Το `select.dataset.api` διαβάζει κάθε attribute `data-api`.
- **`fetch(url)`** στέλνει ένα GET και επιστρέφει ένα `Promise`: μια «υπόσχεση» για απάντηση που θα έρθει
  αργότερα. Το `.then(...)` λέει τι θα γίνει όταν έρθει. Η σελίδα **δεν** περιμένει: ο χρήστης τη βλέπει αμέσως, με
  το «Φόρτωση βιβλίων…», και το `<select>` γεμίζει λίγο μετά.
- **`response.ok`**: το `fetch` **δεν** θεωρεί λάθος ένα 404 ή 500, μόνο το «δεν ήρθε καθόλου απάντηση». Τον κωδικό
  τον ελέγχουμε εμείς.
- **`response.json()`**: JSON → αντικείμενα JavaScript. Το `book.title` είναι το πεδίο `title` του record `Book`.
- **`new Option(text, value)`** βάζει το κείμενο ως **κείμενο**, όχι ως HTML. Αν ένας τίτλος περιείχε
  `<script>`, θα εμφανιζόταν ως γράμματα. Με `innerHTML = '<option>' + book.title + ...` θα εκτελούνταν (**XSS**),
  ακριβώς όπως χωρίς `<c:out>` στη JSP.
- **`option.disabled`** όταν δεν υπάρχουν αντίτυπα: ευκολία για τον χρήστη. Ο έλεγχος που μετράει είναι το **409**
  του API.

> **Προσοχή: `${...}` μέσα σε JSP.** Στη JavaScript γράφουμε συχνά `` `Διαθέσιμα: ${book.available}` `` (template
> literal). Μέσα σε **JSP** όμως, το `${...}` το διαβάζει **πρώτα** το EL στον server, πριν φτάσει η σελίδα στον
> browser. Το `${book.available}` γίνεται κενό (δεν υπάρχει attribute `book`), και ένα `${...}` που δεν είναι έγκυρη
> έκφραση EL δίνει **500** με `ELException: Failed to parse the expression`. Γι' αυτό ενώνουμε strings με `+`. Αν
> χρειάζεστε οπωσδήποτε `${` στη JavaScript, γράψτε `\${`. Ισχύει **και μέσα σε σχόλια** της JavaScript: το EL
> δεν ξέρει τι είναι σχόλιο.

Ανοίξτε τη σελίδα με **F12 → Network**: αυτή τη φορά βλέπετε **δύο** requests. Το πρώτο είναι η σελίδα από το
studentlab. Το δεύτερο, τύπου `fetch`, πηγαίνει **κατευθείαν** στο `/library/api/books`, χωρίς να περάσει από το
studentlab. Πατήστε το για να δείτε το JSON στο **Response**.

---

## 31. Εκτέλεση και δοκιμή

**Run** το `studentlab` (η library πρέπει να τρέχει ήδη), συνδεθείτε, και ανοίξτε έναν φοιτητή.

1. **Ο πίνακας.** Στον `21390001`: «Effective Java» και «Head First Design Patterns» (κόκκινο, εκπρόθεσμο).
2. **Δανεισμός.** Διαλέξτε «Head First Java» → «Δανεισμός». Μήνυμα «Δανείστηκε το «Head First Java» μέχρι ...», και
   το βιβλίο στον πίνακα. Πατήστε **F5**: το μήνυμα δεν ξαναεμφανίζεται (flash).
3. **Το όριο.** Ο φοιτητής έχει τώρα 3 βιβλία. Δανειστείτε ένα τέταρτο: «Ο δανεισμός δεν έγινε: Ο φοιτητής έχει ήδη
   3 βιβλία.».
4. **Χωρίς αντίτυπα.** Το «Clean Code» εμφανίζεται **γκρι** στη λίστα (`διαθέσιμα: 0`) και δεν επιλέγεται.
5. **Επιστροφή.** «Επιστροφή» στο εκπρόθεσμο βιβλίο. Μήνυμα «Επιστράφηκε το ...», και το βιβλίο φεύγει από τον
   πίνακα. Στη λίστα του δανεισμού, τα διαθέσιμα του βιβλίου αυξάνονται κατά 1.
6. **Από την άλλη πλευρά.** Ό,τι κάνατε από τη σελίδα, φαίνεται και στο API:

   ```bash
   curl http://localhost:8080/library/api/students/21390001/loans
   ```

7. **Η βιβλιοθήκη κάτω.** Στο NetBeans, **Services → Servers → Tomcat → Web Applications**, δεξί κλικ στο
   `/library` → **Undeploy**. Ανοίξτε ξανά τη σελίδα του φοιτητή: ανοίγει κανονικά, με «Η βιβλιοθήκη απάντησε με
   κωδικό 404.» στη θέση του πίνακα και «Η βιβλιοθήκη δεν είναι διαθέσιμη» στη λίστα. Τα μαθήματα του φοιτητή
   φαίνονται όπως πάντα. **Run** ξανά το `library` για να επανέλθει.

Στο βήμα 7 ο **Tomcat** απάντησε (404: δεν υπάρχει εφαρμογή `/library`). Αν ήταν κάτω ολόκληρος ο server της
βιβλιοθήκης, π.χ. με λάθος θύρα στο `LIBRARY_URL`, θα βλέπατε «Η βιβλιοθήκη δεν είναι διαθέσιμη αυτή τη στιγμή.»
(`IOException`, ενότητα 27). Δοκιμάστε το: βάλτε `8099` στο `LIBRARY_URL`, **Run**, και μετά ξανά `8080`.

---

## 32. Επέκταση: API key

Αυτή τη στιγμή **οποιοσδήποτε** μπορεί να δανειστεί, να επιστρέψει και να σβήσει βιβλία με ένα curl. Η library
πρέπει να ξέρει **ποιο σύστημα** την καλεί. Η πιο απλή λύση είναι ένα **API key**: ένα μυστικό που ξέρουν μόνο η
library και οι πελάτες της, και που ο πελάτης στέλνει σε κάθε request σε έναν header.

Ο κανόνας μας: η **ανάγνωση** (`GET`) μένει ελεύθερη. Ο κατάλογος μιας βιβλιοθήκης είναι δημόσιος, και τον διαβάζει
και η JavaScript του browser (ενότητα 30). Κάθε **αλλαγή** (`POST`, `PUT`, `PATCH`, `DELETE`) θέλει το header
`X-API-Key`.

### 32.1 Στη library

Μια βοηθητική κλάση για τις ρυθμίσεις του `context.xml` (το ίδιο που κάνει η `getContextVariable` του
`DatabaseConnection`, αλλά δημόσια):

**Αρχείο:** `src/main/java/gr/uniwa/ice/library/config/Settings.java`

```java
package gr.uniwa.ice.library.config;

import javax.naming.Context;
import javax.naming.InitialContext;
import javax.naming.NamingException;

// Διαβάζει μια τιμή <Environment name="..."> του context.xml (όπως στο DatabaseConnection)
public class Settings {

    public static String get(String name) {
        try {
            Context env = (Context) new InitialContext().lookup("java:comp/env");
            return (String) env.lookup(name);
        } catch (NamingException e) {
            throw new IllegalStateException("Δεν βρέθηκε η ρύθμιση " + name + " στο context.xml", e);
        }
    }
}
```

Το φίλτρο:

**Αρχείο:** `src/main/java/gr/uniwa/ice/library/filter/ApiKeyFilter.java`

```java
package gr.uniwa.ice.library.filter;

import gr.uniwa.ice.library.config.Settings;
import gr.uniwa.ice.library.error.ApiError;
import jakarta.ws.rs.container.ContainerRequestContext;
import jakarta.ws.rs.container.ContainerRequestFilter;
import jakarta.ws.rs.core.MediaType;
import jakarta.ws.rs.core.Response;
import jakarta.ws.rs.ext.Provider;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.Set;

/**
 * Όποιος ΔΙΑΒΑΖΕΙ (GET) δεν χρειάζεται κλειδί. Όποιος ΑΛΛΑΖΕΙ κάτι (POST, PUT,
 * PATCH, DELETE) πρέπει να στείλει το header  X-API-Key: <το κλειδί>.
 *
 * Είναι το αντίστοιχο του AuthenticationFilter του studentlab, αλλά για το API:
 * τρέχει πριν από κάθε resource method.
 */
@Provider
public class ApiKeyFilter implements ContainerRequestFilter {

    private static final Set<String> READ_ONLY = Set.of("GET", "HEAD", "OPTIONS");

    @Override
    public void filter(ContainerRequestContext request) {
        if (READ_ONLY.contains(request.getMethod())) {
            return;                                    // ελεύθερη ανάγνωση
        }

        String sent = request.getHeaderString("X-API-Key");
        String expected = Settings.get("API_KEY");

        if (sent == null || !sameText(sent, expected)) {
            // abortWith: σταματάμε εδώ, η resource method δεν καλείται ποτέ
            request.abortWith(Response.status(Response.Status.UNAUTHORIZED)
                    .type(MediaType.APPLICATION_JSON)
                    .entity(new ApiError(401, "Λείπει ή είναι λάθος το X-API-Key.", null))
                    .build());
        }
    }

    // Σύγκριση σε σταθερό χρόνο, όπως με τα hashes των κωδικών (lab-sessions-auth)
    private static boolean sameText(String a, String b) {
        return MessageDigest.isEqual(a.getBytes(StandardCharsets.UTF_8), b.getBytes(StandardCharsets.UTF_8));
    }
}
```

Ένα **`ContainerRequestFilter`** είναι για το Jersey ό,τι είναι ένα `Filter` για τον Tomcat
([lab-sessions-auth, ενότητα 18](lab-sessions-auth.md#18-το-authenticationfilter)): τρέχει πριν από κάθε resource
method. Αντί για `chain.doFilter(...)`, αν όλα είναι εντάξει απλώς επιστρέφει. Αν όχι, καλεί **`abortWith(...)`**,
και η απάντηση φεύγει χωρίς να κληθεί το resource. Το **401 Unauthorized** σημαίνει «δεν ξέρω ποιος είσαι»
([ενότητα 5](#5-οι-κωδικοί-απάντησης-σε-ένα-api)).

Και το κλειδί, στο `context.xml` της library:

**Αρχείο:** `src/main/webapp/META-INF/context.xml` της **library** (προσθήκη)

```xml
    <!-- Το κλειδί που πρέπει να στέλνουν όσοι αλλάζουν δεδομένα (POST/PUT/PATCH/DELETE) -->
    <Environment name="API_KEY" value="dev-key-change-me"
                 type="java.lang.String" override="false"/>
```

**Run** και δοκιμάστε:

```bash
# GET: ελεύθερο → 200
curl -i http://localhost:8080/library/api/books/1

# POST χωρίς κλειδί → 401
curl -i -X POST http://localhost:8080/library/api/loans \
     -H "Content-Type: application/json" -d '{"am": 21390002, "bookId": 2}'

# POST με το κλειδί → 201
curl -i -X POST http://localhost:8080/library/api/loans \
     -H "X-API-Key: dev-key-change-me" \
     -H "Content-Type: application/json" -d '{"am": 21390002, "bookId": 2}'
```

Από εδώ και πέρα, οι εντολές curl των ενοτήτων 21 και 22 που **αλλάζουν** κάτι θέλουν κι αυτές το
`-H "X-API-Key: dev-key-change-me"`.

### 32.2 Στο studentlab

Ανοίξτε τώρα τη σελίδα ενός φοιτητή και δοκιμάστε έναν δανεισμό: «Ο δανεισμός δεν έγινε: Λείπει ή είναι λάθος το
X-API-Key.». Η λίστα και ο πίνακας δουλεύουν (είναι `GET`). Το studentlab πρέπει να στέλνει το κλειδί.

**Αρχείο:** `src/main/webapp/META-INF/context.xml` του **studentlab** (προσθήκη)

```xml
    <!-- Το κλειδί για τις αλλαγές (δανεισμός, επιστροφή). Μένει στον server: δεν φτάνει ποτέ στον browser. -->
    <Environment name="LIBRARY_API_KEY" value="dev-key-change-me"
                 type="java.lang.String" override="false"/>
```

Στον `LibraryClient`, **μία** γραμμή στη `newRequest`, και κάθε request το στέλνει:

**Αρχείο:** `src/main/java/gr/uniwa/ice/studentlab/library/LibraryClient.java` (η `newRequest`)

```java
    // Κοινό ξεκίνημα για κάθε request: URL, Accept, API key και timeout για όλη την απάντηση
    private static HttpRequest.Builder newRequest(String path) {
        return HttpRequest.newBuilder(URI.create(baseUrl() + path))
                .header("Accept", "application/json")
                .header("X-API-Key", getContextVariable("LIBRARY_API_KEY"))
                .timeout(Duration.ofSeconds(5));
    }
```

**Run** το studentlab, και ο δανεισμός δουλεύει ξανά.

Τώρα φαίνεται γιατί οι αλλαγές περνούν από τον **server** μας (ενότητα 24). Αν τον δανεισμό τον έκανε η JavaScript
με `fetch`, το κλειδί θα έπρεπε να είναι μέσα στη σελίδα, και ο καθένας θα το έβλεπε με **F12**. Στον server, το
κλειδί δεν φεύγει ποτέ από το `context.xml`.

> **Στην πράξη:** το API key ταυτοποιεί **ένα σύστημα**, όχι έναν χρήστη. Η library ξέρει ότι την καλεί το
> studentlab, όχι **ποιος** χρήστης του studentlab πάτησε το κουμπί. Αυτό είναι ευθύνη του studentlab (login,
> ρόλοι). Για πιο σύνθετες περιπτώσεις υπάρχουν πρότυπα όπως το **OAuth 2.0** και τα **JWT**. Και πάντα **HTTPS**:
> σε απλό HTTP το κλειδί ταξιδεύει ως κείμενο, και όποιος «ακούει» το δίκτυο το διαβάζει.

---

## 33. Επέκταση: CORS

Στην [ενότητα 12.1](#121-sameorigin-και-cors) είδαμε ότι το `fetch` δουλεύει χωρίς CORS μόνο όταν η σελίδα και το
API έχουν το **ίδιο origin**. Το δικό μας `fetch` δούλεψε, γιατί και τα δύο είναι στο `http://localhost:8080`. Ας το
χαλάσουμε επίτηδες.

### 33.1 Το πρόβλημα

Ανοίξτε το studentlab από τη διεύθυνση **<http://127.0.0.1:8080/studentlab/>** αντί για `localhost`. Είναι ο ίδιος
υπολογιστής και ο ίδιος Tomcat, αλλά για τον browser είναι **άλλος host**, άρα άλλο origin. Χρειάζεται νέο login,
γιατί και τα cookies ανήκουν σε host (το `JSESSIONID` του `localhost` δεν στέλνεται στο `127.0.0.1`).

Ανοίξτε έναν φοιτητή:

- Ο **πίνακας** των δανεισμών εμφανίζεται κανονικά. Τον έφερε ο **server**, και για τον server δεν υπάρχει CORS.
- Η **λίστα** των βιβλίων λέει «Η βιβλιοθήκη δεν είναι διαθέσιμη». Στο **F12 → Console**:

  ```
  Access to fetch at 'http://localhost:8080/library/api/books' from origin 'http://127.0.0.1:8080'
  has been blocked by CORS policy: No 'Access-Control-Allow-Origin' header is present on the requested resource.
  ```

Και όμως, στο **Network** το request στο `/library/api/books` έγινε και η library απάντησε **200** με τα βιβλία. Ο
browser **πήρε** την απάντηση, αλλά **δεν** την έδωσε στη JavaScript, επειδή η library δεν είπε ότι το επιτρέπει.

### 33.2 Η λύση: Access-Control-Allow-Origin

Ένα φίλτρο στη library, που τρέχει **μετά** το resource και προσθέτει τον header στην απάντηση:

**Αρχείο:** `src/main/java/gr/uniwa/ice/library/filter/CorsFilter.java`

```java
package gr.uniwa.ice.library.filter;

import gr.uniwa.ice.library.config.Settings;
import jakarta.ws.rs.container.ContainerRequestContext;
import jakarta.ws.rs.container.ContainerResponseContext;
import jakarta.ws.rs.container.ContainerResponseFilter;
import jakarta.ws.rs.ext.Provider;
import java.util.Arrays;
import java.util.List;

/**
 * CORS: λέει στον browser ποιες ΑΛΛΕΣ σελίδες (origins) επιτρέπεται να διαβάσουν
 * τις απαντήσεις μας με fetch. Τρέχει ΜΕΤΑ από το resource, πάνω στην απάντηση.
 *
 * Επιτρέπουμε μόνο ανάγνωση (GET): οι αλλαγές γίνονται από servers, με το API key.
 */
@Provider
public class CorsFilter implements ContainerResponseFilter {

    @Override
    public void filter(ContainerRequestContext request, ContainerResponseContext response) {
        String origin = request.getHeaderString("Origin");   // το στέλνει ο browser σε cross-origin fetch
        if (origin == null || !"GET".equals(request.getMethod())) {
            return;
        }

        // ALLOWED_ORIGINS="http://127.0.0.1:8080,http://localhost:3000" στο context.xml
        List<String> allowed = Arrays.stream(Settings.get("ALLOWED_ORIGINS").split(","))
                .map(String::trim)
                .toList();

        if (allowed.contains(origin)) {
            response.getHeaders().putSingle("Access-Control-Allow-Origin", origin);
            response.getHeaders().add("Vary", "Origin");   // η απάντηση διαφέρει ανά Origin (για caches)
        }
    }
}
```

**Αρχείο:** `src/main/webapp/META-INF/context.xml` της **library** (προσθήκη)

```xml
    <!-- Ποιες σελίδες άλλων origins μπορούν να διαβάσουν το API με fetch (CORS) -->
    <Environment name="ALLOWED_ORIGINS" value="http://127.0.0.1:8080"
                 type="java.lang.String" override="false"/>
```

**Run** τη library και ανανεώστε τη σελίδα στο `127.0.0.1`: η λίστα γεμίζει. Με curl, στέλνοντας με το χέρι τον
header `Origin` που θα έστελνε ο browser:

```bash
curl -i -H "Origin: http://127.0.0.1:8080" http://localhost:8080/library/api/books/1
# Access-Control-Allow-Origin: http://127.0.0.1:8080

curl -i -H "Origin: http://evil.example" http://localhost:8080/library/api/books/1
# κανένας header Access-Control-*: ο browser θα μπλόκαρε τη σελίδα του evil.example
```

- **`ContainerResponseFilter`**: το αντίστοιχο του `ContainerRequestFilter` για την **απάντηση**. Παίρνει και το
  request (για να δει το `Origin`) και την απάντηση (για να προσθέσει headers).
- **Λίστα επιτρεπτών origins**, όχι `*`. Το `Access-Control-Allow-Origin: *` θα επέτρεπε σε **κάθε** site να
  διαβάζει το API μας από τον browser των επισκεπτών του. Για έναν δημόσιο κατάλογο βιβλίων θα ήταν ίσως αποδεκτό,
  αλλά η καλή συνήθεια είναι να λέμε **ποιους** εμπιστευόμαστε.
- **`Vary: Origin`**: η απάντηση διαφέρει ανάλογα με το `Origin`. Λέει σε caches (proxies, CDN) να μη δώσουν σε ένα
  origin την απάντηση που φτιάχτηκε για άλλο.
- **Μόνο για `GET`.** Το `fetch` μας στέλνει μόνο `Accept`, οπότε είναι «απλό» request και ο browser το στέλνει
  κατευθείαν. Ένα `POST` με `Content-Type: application/json` ή με header `X-API-Key` θα προκαλούσε πρώτα ένα
  **preflight** `OPTIONS`. Το φίλτρο μας δεν απαντά θετικά στο preflight, οπότε ο browser δεν θα έστελνε το
  πραγματικό request. Αυτό θέλουμε: οι αλλαγές γίνονται από servers, με το κλειδί.

> **Το CORS δεν είναι προστασία του API.** Το curl, το Postman, ένας Java client, αγνοούν το CORS εντελώς: η
> `evil.example` πήρε κι αυτή **200**, απλώς χωρίς τον header. Το CORS προστατεύει τους **χρήστες ενός browser**,
> ώστε μια κακόβουλη σελίδα να μη διαβάζει με τα δικά τους cookies δεδομένα από άλλα sites. Την προστασία του API την
> κάνει το API key (ενότητα 32).

> **Ο κώδικας μέχρι εδώ:** τα δύο projects όπως είναι στο τέλος της ενότητας 33, με το API key και το CORS:
>
> - **[library.zip](library.zip)**: το REST API. Περιέχει και το `library.sql` της
>   [ενότητας 14](#14-η-βάση-library).
> - **[studentlab-rest.zip](studentlab-rest.zip)**: το studentlab που καλεί τη βιβλιοθήκη. Χρειάζεται τη βάση του
>   lab-db και τον πίνακα `users` του [lab-sessions-auth](lab-sessions-auth.md#11-ο-πίνακας-users).

---

## Συχνά προβλήματα

### Στη library

| Πρόβλημα | Αιτία / Λύση |
|----------|--------------|
| **404** σε κάθε `/library/api/...`, ενώ το `/library/` ανοίγει | Το Jersey δεν ξεκίνησε. Ελέγξτε: η `LibraryApplication` κάνει `extends Application` και έχει `@ApplicationPath("/api")`· τα dependencies του Jersey είναι στο pom **χωρίς** `provided`· μετά από αλλαγή στο pom, **Clean and Build**. |
| `IllegalStateException: InjectionManagerFactory not found` | Λείπει το `jersey-hk2` από το pom (15.1). |
| `MessageBodyWriter not found for media type=application/json` | Λείπει το `jersey-media-json-jackson`. Χωρίς αυτό το Jersey δεν ξέρει να γράψει JSON. |
| `ClassNotFoundException` / `NoSuchMethodError` με `jakarta.ws.rs` κατά την εκκίνηση | Ανακατεμένες εκδόσεις: όλα τα κομμάτια του Jersey πρέπει να έχουν την **ίδια** έκδοση (`${jersey.version}`). Με Tomcat 10.1, Jersey **3.1.x**. |
| **500** σε ό,τι έχει `Loan`, και στο Output `Java 8 date/time type java.time.LocalDate not supported` | Λείπει το `jackson-datatype-jsr310` ή η `JacksonConfig` (17.1). Ελέγξτε ότι η `JacksonConfig` έχει `@Provider`. |
| Οι ημερομηνίες έρχονται ως `[2026,12,25]` | Λείπει το `.disable(SerializationFeature.WRITE_DATES_AS_TIMESTAMPS)` από την `JacksonConfig`. |
| **415 Unsupported Media Type** σε `POST`/`PUT` | Λείπει το `-H "Content-Type: application/json"` (ενότητα 21.1). |
| **400 Μη έγκυρο JSON** με curl στα Windows | Τα μονά εισαγωγικά δεν δουλεύουν στο cmd ([ενότητα 11](#11-εργαλεία-για-να-δοκιμάζουμε-ένα-api)). |
| Ελληνικοί τίτλοι ως `Î’Î¬ÏƒÎµÎ¹Ï‚` ή `????` | Το script της βάσης έτρεξε χωρίς `SET NAMES utf8mb4` (ενότητα 14). Σβήστε τη βάση και ξανατρέξτε το. |
| `Access denied for user 'library'@'...'` | Ο χρήστης δεν φτιάχτηκε, ή λάθος κωδικός στο `context.xml`. Με Docker, ο χρήστης πρέπει να είναι `'library'@'%'`. |
| Στο Output: `JAXBContext implementation could not be found. WADL feature is disabled.` | Αβλαβές. Φεύγει με την `getProperties()` της `LibraryApplication` (ενότητα 16). |

### Στο studentlab

| Πρόβλημα | Αιτία / Λύση |
|----------|--------------|
| **500**, `PropertyNotFoundException: Property [bookTitle] not found on type ...Loan` | Η `Loan` του studentlab είναι record. Στον Tomcat 10.1 η JSP θέλει getters (ενότητα 26). |
| **500**, `ELException: Failed to parse the expression [${...}]` | Ένα `${...}` της JavaScript μέσα στη JSP, ακόμα και σε σχόλιο (ενότητα 30). Γράψτε `\${` ή ενώστε strings με `+`. |
| «Η βιβλιοθήκη δεν είναι διαθέσιμη αυτή τη στιγμή.» | Ο server της library δεν απαντά: λάθος θύρα ή host στο `LIBRARY_URL`. Ανοίξτε το URL στον browser. |
| «Η βιβλιοθήκη απάντησε με κωδικό 404.» | Ο Tomcat απαντά, αλλά όχι η library: δεν είναι deployed, ή το `LIBRARY_URL` δεν τελειώνει σε `/library/api`. |
| «Λείπει ή είναι λάθος το X-API-Key.» στον δανεισμό | Το `LIBRARY_API_KEY` του studentlab δεν είναι ίδιο με το `API_KEY` της library, ή λείπει η γραμμή `X-API-Key` από τη `newRequest`. Μετά από αλλαγή στο `context.xml`: **Run**. |
| `UnrecognizedPropertyException: Unrecognized field "am"` | Λείπει το `@JsonIgnoreProperties(ignoreUnknown = true)` από τη `Loan` (ενότητα 26). |
| Η λίστα των βιβλίων μένει στο «Φόρτωση βιβλίων…» | Λάθος στη JavaScript. Δείτε το **F12 → Console**. |
| Η λίστα λέει «Η βιβλιοθήκη δεν είναι διαθέσιμη», ενώ ο πίνακας δουλεύει | Το πρόβλημα είναι μόνο στον browser: CORS (ανοίξατε τη σελίδα από άλλο host, 33.1), ή το `LIBRARY_URL` δείχνει σε διεύθυνση που ο server βλέπει αλλά ο browser όχι. |
| Η σελίδα του φοιτητή αργεί 5 δευτερόλεπτα να ανοίξει | Ο server της library δέχεται τη σύνδεση αλλά δεν απαντά: το `timeout(5")` της `newRequest` σώζει τη σελίδα. Ελέγξτε τη library. |

---

## Ασκήσεις

1. **Αναζήτηση στη λίστα.** Πάνω από το `<select>` του δανεισμού, βάλτε ένα `<input type="search">`. Σε κάθε
   πλήκτρο (`input` event), ξαναφέρτε τα βιβλία με `fetch(api + '/books?q=' + encodeURIComponent(text))`. Γιατί
   χρειάζεται το `encodeURIComponent`; Δοκιμάστε την αναζήτηση `C++` με και χωρίς αυτό.
2. **Ιστορικό.** Κάτω από τους ενεργούς δανεισμούς, δείξτε **όλο** το ιστορικό του φοιτητή, με ημερομηνία
   επιστροφής. Χρειάζεστε μια νέα μέθοδο στον `LibraryClient` που καλεί το `/students/{am}/loans` **χωρίς**
   `?active=true`, και ένα πεδίο `returnedAt` στη `Loan` του studentlab. Χρειάστηκε κάποια αλλαγή στη library;
3. **Ανανέωση δανεισμού.** Στη library: ένας δανεισμός ανανεώνεται για άλλες 14 ημέρες, **μία** φορά, και μόνο αν
   δεν είναι εκπρόθεσμος. Σχεδιάστε το **πριν** το γράψετε: `PATCH /loans/{id}` με `{"renew": true}`, ή
   `POST /loans/{id}/renewals`; Ποιοι κωδικοί για «έχει ήδη ανανεωθεί» και «είναι εκπρόθεσμος»; Τι αλλάζει στον
   πίνακα `loans`; Μετά προσθέστε κουμπί «Ανανέωση» στο studentlab.
4. **Ποιος επιστρέφει τι;** Ο `ReturnController` επιστρέφει όποιον δανεισμό του πει η φόρμα. Αλλάξτε το
   `loanId=1` με F12 σε μια σελίδα άλλου φοιτητή: επιστρέφεται το βιβλίο κάποιου άλλου, και το redirect πάει σε
   λάθος σελίδα. Διορθώστε το: πριν από την επιστροφή, φέρτε τον δανεισμό (`GET /loans/{id}`) και ελέγξτε ότι το
   `am` του είναι ο φοιτητής της φόρμας.
5. **Race condition.** Το «Clean Code» έχει 1 αντίτυπο. Επιστρέψτε το, και στείλτε **ταυτόχρονα** δύο δανεισμούς
   για αυτό:

   ```bash
   for am in 21390003 21390004; do
     curl -s -X POST http://localhost:8080/library/api/loans -H "X-API-Key: dev-key-change-me" \
          -H "Content-Type: application/json" -d "{\"am\": $am, \"bookId\": 6}" &
   done; wait
   ```

   Μερικές φορές πετυχαίνουν **και οι δύο**, και το `available` γίνεται `-1`. Γιατί; (Υπόδειξη: τι γίνεται αν και τα
   δύο requests κάνουν τον έλεγχο `available() <= 0` πριν κάνει κάποιο το `INSERT`;) Πώς θα το λύνατε με ένα
   transaction και `SELECT ... FOR UPDATE` στη γραμμή του βιβλίου;
6. **Σελιδοποίηση.** Με 10.000 βιβλία, το `GET /books` είναι πολύ μεγάλο. Προσθέστε `?page=1&size=20`
   (`LIMIT ? OFFSET ?` στη SQL), με προεπιλογές αν λείπουν, και **400** αν `size > 100`. Στείλτε το σύνολο σε έναν
   header `X-Total-Count`. Πώς τον διαβάζει η JavaScript; (`response.headers.get(...)`. Προσοχή: σε cross‑origin
   fetch, ένας μη τυπικός header δεν είναι ορατός χωρίς `Access-Control-Expose-Headers`.)
7. **Jakarta REST Client.** Ξαναγράψτε την `activeLoans` με τον client του Jersey (dependencies
   `jersey-client`, `jersey-hk2` και `jersey-media-json-jackson` στο studentlab):
   `ClientBuilder.newClient().target(url).path("students/{am}/loans").resolveTemplate("am", am).queryParam("active", true).request(MediaType.APPLICATION_JSON).get(new GenericType<List<Loan>>() { })`.
   Συγκρίνετε με τον `HttpClient`: τι κάνει μόνος του, και τι χάνετε από τα μάτια σας;
8. **Εκπρόθεσμοι για τον διαχειριστή.** Προσθέστε στη library το `GET /loans?overdue=true`, με όλους τους
   εκπρόθεσμους δανεισμούς. Στο studentlab, μια σελίδα `/students/overdue`, μόνο για διαχειριστές (AdminFilter), με
   **ονοματεπώνυμο** φοιτητή, τίτλο και ημέρες καθυστέρησης. Το ονοματεπώνυμο δεν το ξέρει η library: από πού θα το
   πάρετε, και πόσα SQL queries κάνει η σελίδα σας για 50 εκπρόθεσμους;
