# Retrieval of Genetic Information from National Center for
# Biotechnology Information Database

Mr. Daniel Roberts

Abstract— Information storage and retrieval systems are
foundational to modern genetic science, enabling efficient man-
agement and utilization of the rapidly expanding volume of
genomic data produced over the past two decades. As biological
databases grow in size and complexity, robust software archi-
tectures are required to ensure that genetic information remains
searchable, accessible, and interoperable across platforms. The
program presented in this work applies established information
retrieval principles through a RESTful API design to interface
with the National Center for Biotechnology Information (NCBI)
BLAST-N web services. This approach allows a single nucleotide
query to be systematically distributed across multiple globally
maintained databases, consolidating results into a unified re-
sponse. By leveraging standardized web protocols, the system
abstracts the underlying data storage mechanisms and network
interactions, providing a scalable and maintainable solution
for genomic information retrieval. Additionally, the program
automates request handling, result polling, and data parsing,
reducing the need for specialized knowledge of BLAST-N’s
API architecture while preserving the accuracy and reliability
of the retrieved information. This work demonstrates how
software engineering practices can be applied to large-scale
biological data systems to improve accessibility, efficiency, and
reproducibility in genomic research.

### I. INTRODUCTION
Information retrieval and storage are foundational to mod-
ern genetic science, underpinning many of the most signifi-
cant advances of the past two decades. Rapid improvements
in sequencing technologies have driven exponential growth in
genomic data, producing datasets of unprecedented scale and
complexity. Even a single genome contains vast amounts of
information, making efficient storage, retrieval, and analysis
increasingly critical as data accumulation accelerates. As a
result, there is a growing demand for computational systems
that enable genetic information to be accessed quickly,
searched accurately, and integrated seamlessly into down-
stream analyses across domains such as gene identification,
disease association, evolutionary biology, and biotechnology.
Web-service-based genetic databases employ a variety
of access mechanisms and data formats, reflecting differ-
ences in underlying storage architectures and organizational
standards. In some cases, overlapping interfaces allow a
single program to query multiple databases simultaneously.
Notably, the National Center for Biotechnology Information
(NCBI) collaborates with European counterparts at the Eu-
ropean Molecular Biology Lab - European Bioinformatics
Institute (EMBL-EBI) to integrate and cross-reference their
databases where current informatics technologies permit
[2]. This interoperability enables universities and research
laboratories worldwide to share and leverage vast genomic
resources. However, the heterogeneity of database structures,
access protocols, and data representations presents ongoing
challenges for the design of unified and efficient information
retrieval software.

### II. METHODOLOGY
The program developed for this work utilizes a RESTful
API architecture to interface with the BLAST-N search
tools provided by the National Center for Biotechnology
Information (NCBI). The primary objective of the sys-
tem is to accept a short fragment of nucleotide sequence
data—no less than 60 nucleotides in length—and identify
candidate genes to which the sequence may belong. This is
achieved by submitting the sequence to BLAST-N, searching
across the nucleotide databases accessible through NCBI,
and retrieving a ranked list of potential matches. From this
list, the program then extracts detailed information about
selected candidate genes, including identifiers, descriptions,
and alignment statistics. The methodology is divided into two
major components: the use of the BLAST API for sequence
alignment and gene identification, and the RESTful API
framework that governs communication, data transfer, and
result handling.

### A. BLAST API
The Basic Local Alignment Search Tool for nucleotides
(BLAST-N) is a widely used algorithm designed to compare
nucleotide sequences against large biological databases in
order to identify regions of similarity. In this program,
BLAST-N serves as the core analytical engine responsible for
transforming a short input sequence into biologically mean-
ingful results. The BLAST API provided by NCBI allows
external programs to submit sequence queries, monitor job
execution, and retrieve alignment results programmatically,
eliminating the need for manual interaction through a web
browser.
The methodology begins by validating the input nucleotide
sequence to ensure it meets the minimum length require-
ments for BLAST-N searches. This threshold helps ensure
statistically meaningful alignments and reduces the likeli-
hood of spurious matches. Once validated, the sequence is
submitted to the BLAST-N service using the appropriate
program parameters, including the selection of nucleotide
databases available through NCBI. These databases include a
wide range of curated and non-curated sequence collections,
enabling comprehensive searches across multiple organisms
and genomic contexts.
Upon submission, BLAST-N performs a heuristic local
alignment process that identifies regions of similarity be-
tween the query sequence and database entries. The al-
gorithm scores these alignments based on factors such as
sequence identity, alignment length, mismatches, and gaps.
The resulting matches are ranked using expectation values
(E-values), which estimate the probability of observing a
match of similar quality by chance. Lower E-values indicate
more statistically significant alignments and are therefore
prioritized in the returned results.
The program retrieves the BLAST output in XML format,
which provides a structured representation of alignment
data. This includes information such as hit identifiers, gene
or sequence descriptions, alignment scores, E-values, and
positional data. Parsing this XML output allows the program
to systematically extract relevant fields and construct a list of
candidate genes associated with the input sequence fragment.
By focusing on high-confidence matches, the system narrows
the results to a manageable subset suitable for further anal-
ysis.
An important methodological consideration is the inter-
pretation of BLAST-N results. Because short nucleotide
fragments may align to multiple regions across different
genes or organisms, the program does not assume a sin-
gle correct match. Instead, it presents multiple plausible
candidates, allowing further selection based on additional
criteria such as organism, functional annotation, or alignment
quality. Overall, the BLAST API enables reliable, scalable,
and automated sequence comparison, forming the biological
foundation of the program’s methodology.

### B. RESTful API
The RESTful API architecture underpins the software
engineering design of the program, enabling efficient com-
munication between the client application and the remote
BLAST services hosted by NCBI. Representational State
Transfer (REST) is a widely adopted architectural style for
distributed systems, emphasizing stateless communication,
standardized interfaces, and resource-based interactions over
HTTP. These principles make REST particularly well-suited
for large-scale information retrieval systems such as genomic
databases.
In this methodology, RESTful communication is used to
submit BLAST-N requests, poll for job completion, and
retrieve result data. Each interaction with the NCBI service is
performed through HTTP requests, typically using standard
methods such as GET and POST. When a sequence query is
submitted, the program issues a POST request containing the
nucleotide data and associated parameters. NCBI responds
with a unique request identifier, which the program stores
and uses to track the status of the BLAST job.
Because BLAST searches can be computationally inten-
sive, especially when querying large databases, results are
not returned immediately. Instead, the program employs a
polling mechanism, periodically sending GET requests to
check whether the job has completed. NCBI requested that
programs not poll the system for updates more often than
once a minute, so this program plays it safe by waiting
70 seconds between update requests. This design avoids
blocking execution and aligns with RESTful principles by
keeping each request stateless and independent. Once the
job is marked as complete, the program issues another GET
request to retrieve the final BLAST output.
The RESTful design also enforces a clear separation
between data retrieval and data processing. The NCBI servers
handle sequence alignment and database access, while the
client-side program focuses on request orchestration, error
handling, and result interpretation. This division of responsi-
bilities improves maintainability and scalability, as changes
to database infrastructure or alignment algorithms do not
require modifications to the client logic as long as the API
interface remains consistent.
Another key aspect of the RESTful methodology is stan-
dardized data representation. By requesting results in XML
format, the program ensures that responses are machine-
readable and structured in a predictable hierarchy. This
enables robust parsing and reduces the likelihood of errors
caused by format inconsistencies. Additionally, RESTful
APIs facilitate interoperability, allowing the program to be
extended in the future to support other sequence analysis
tools or databases with minimal architectural changes.
From a software engineering perspective, the RESTful
approach improves accessibility and reproducibility. Re-
searchers can run the program on different systems with-
out requiring local copies of massive genomic databases,
relying instead on NCBI’s centralized infrastructure. Further-
more, RESTful APIs enable automation, allowing sequence
searches to be integrated into larger pipelines for genomic
analysis, annotation, or educational use. By leveraging REST
principles, the program demonstrates how modern web-based
information retrieval techniques can be effectively applied to
large-scale biological data systems.

### III. FUNCTIONAL VALIDATION OF BLAST-N RETRIEVAL
### AND PARSING
To evaluate the functional correctness of the program, a
series of validation tests were conducted using nucleotide
sequences derived from well-characterized genes with known
BLAST-N results. These sequences were selected to ensure
that expected alignments, gene identifiers, and statistical
metrics were already established in the NCBI databases.
The program’s output was then compared directly against
results obtained through the NCBI BLAST web interface
using identical query parameters.
Each test sequence was submitted to the program, which
issued a BLAST-N query via the NCBI REST API and
retrieved results in XML format. The program parsed the
returned output to extract candidate gene identifiers, align-
ment scores, E-values, and descriptive metadata. In parallel,
the same sequences were submitted manually to the NCBI
BLAST-N web interface. The top-ranked hits and associated
Gene Tested Manual Top Hit Program Top Hit Correct Gene Position
AL627309 - 661 M57752.1 M57752 10 and 8
AL627309 - 61 AL627309.15 AL627309 1 and 1
AL121956 - 61 AL121956.21 AL121956 1 and 1
AL121956 - 1021 AL121956.21 AL121956 1 and 1
TABLE I
VALIDATION TESTING OF FOUR DIFFERENT SECTIONS OF TWO
DIFFERENT GENES.
alignment statistics from both methods were compared to
assess consistency and correctness.

### IV. OBSERVATIONS
Across all test cases, the program successfully submitted
nucleotide queries to the BLAST-N service and retrieved
results without failure. The top-ranked BLAST hits returned
by the program consistently matched those obtained through
the NCBI web interface. Alignment statistics, including E-
values and bit scores, were identical or differed only within
expected numerical precision limits attributable to formatting
and rounding. Gene identifiers and descriptive annotations
were parsed correctly and corresponded to the appropriate
database entries.

### V. CONCLUSIONS
The above results indicate that the program performs
BLAST-N submission, result retrieval, and output pars-
ing correctly, and that it produces biologically meaningful
candidate gene matches consistent with established NCBI
BLAST results. The agreement between automated and man-
ual queries validates both the correctness of the RESTful
interaction and the reliability of the XML parsing logic.
For possible future work, I will be investing time into
developing a way to find multiple genes and pull up the
information. For now, I slapped a simple GUI onto my
program using Tkinter Python library. The GUI will allow
a user to enter either a gene sequence, or load in a FASTA
file from their computer to use as a search term. I will be
testing the FASTA file utility in future work as well.

### ACKNOWLEDGMENT
Author would like to thank Dr. Rodrigue Rizk the instruc-
tor for Information Storage and Retrieval and Dr. KC Santosh
the Chair of the Computer Science Department of University
of South Dakota. Their guidance has been invaluable for the
creation of this work.

### REFERENCES
[1] Madden T. The BLAST Sequence Analysis Tool. 2013 Mar 15. In:
The NCBI Handbook [Internet]. 2nd edition. Bethesda (MD): National
Center for Biotechnology Information (US); 2013-. Available from:
https://www.ncbi.nlm.nih.gov/books/NBK153387/

[2] F. Madeira et al., ‘Using EMBL-EBI Services via Web Interface and
Programmatically via Web Services’, Current Protocols, vol. 4, no. 6,
p. e1065, 2024.
