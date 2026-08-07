# Email to MRC Unit The Gambia (draft)

**Status: draft, not sent.** Read it, change anything that does not sound like
you, then send it yourself. An email that sounds like someone else wrote it is
worse than a plainer one in your own voice.

## Before you send

1. **Find a named person.** A generic `info@` address will sit in a queue. Look
   for someone in the Population Health or Epidemiology theme, or one of the
   authors listed on the Farafenni or Basse cohort profile papers. Writing to a
   named person whose work is close to yours is the main thing that separates a
   reply from silence.
2. **Attach the PDF** (`paper/gambia-mortality-uncertainty.pdf`) rather than
   relying on the repository link. People open attachments. Few click through to
   GitHub on a first email.
3. **Send from your university address** (`abalisa@st.knust.edu.gh`).
4. **Send on a Tuesday, Wednesday or Thursday morning.** Monday mornings go on
   inbox triage and Friday afternoons get lost.
5. **Follow up once,** after about ten working days, then leave it.

Replace `[NAME]`, add your phone number, and check the attachment is actually
attached.

---

**Subject:** Request for Gambian mortality data to validate a forecasting result (BSc Statistics student, KNUST)

---

Dear Dr [NAME],

I am a Gambian student in the third year of a BSc in Statistics at KNUST in
Ghana. I am writing because I have a result on mortality forecasting for The
Gambia that I cannot validate properly without directly observed mortality data,
and the Farafenni and Basse surveillance systems are the only Gambian source I
am aware of.

Briefly, the result is as follows. Standard mortality models applied to The
Gambia produce prediction intervals that look far too narrow. For life
expectancy in 2074, three different methods give a range of three to five years,
while the UN probabilistic projection gives about twenty. I tested the two
explanations that seemed most likely and neither held up. Successive WPP
revisions agree closely with one another, so unpropagated reconstruction
uncertainty does not account for it, and the Lee-Carter drift is stable within
its own standard error. The explanation that does fit is the innovation
variance. Fitting the same model to thirty countries, median innovation standard
deviation is 2.95 where civil registration is complete and 1.02 where it is not.
The Gambia sits at 1.02. Reconstruction interpolates sparse survey and census
observations through model life tables, which suppresses the short-term
variation that this parameter is meant to capture.

My difficulty is that I am currently inferring what The Gambia's volatility
should be by borrowing from countries such as Sweden and Japan, which differ
from The Gambia in income, age structure and almost everything else that might
matter. I can only bound the effect between roughly 1.6 and 2.9 as a result.
Farafenni, running since 1981, and Basse, since 2007, are directly observed
Gambian mortality. They would let me estimate the parameter for this population
rather than importing it, which would replace the weakest step in the argument.

I would be grateful for your view on any of the following.

1. Whether there is a route, such as a student attachment, a supervised project
   or a data-sharing agreement, through which I could work with aggregate
   life-table data from the two sites. I do not need individual-level records.
   Period life tables or age-specific death rates by year would be enough.
2. Whether anyone at the Unit would consider advising on or co-authoring this
   work. I am aware that a single-authored undergraduate submission is at a
   disadvantage in review, and I would benefit more from someone who knows this
   data well telling me where I have gone wrong.
3. If neither is possible, whether you could point me to published life tables
   from the sites that I could digitise myself. That alone would improve the
   paper.

The work is public and reproducible. The code is at
<https://github.com/Balisa50/gambia-population-projection>, every number in the
attached draft is produced by a named script in it, and the data are downloaded
at a pinned commit, so anything I claim can be checked directly.

I should say plainly that this started as a self-directed project and that my
first two hypotheses were both wrong. I am writing anyway because the question
matters for The Gambia in particular. Population and mortality projections feed
into planning for schools, clinics and pensions, and they are currently
published with intervals that I believe are too narrow, in a country where there
is little data available to check them against.

Thank you for your time.

Yours sincerely,

Abdoulie Balisa
BSc Statistics, Kwame Nkrumah University of Science and Technology
abalisa@st.knust.edu.gh
[phone number]
<https://github.com/Balisa50/gambia-population-projection>

---

## Notes on why it is written this way

**The finding comes before the request.** A busy researcher can decide within
two paragraphs whether this is worth their attention. Student emails often open
with several lines of introduction and background, which asks the reader to
invest before they know what is being offered.

**The request is graduated.** Three options are listed in descending order of
what they cost the recipient. Someone who cannot arrange the first can still do
the third, which gives them a way to be useful rather than a single question
they have to decline.

**It reports that the first two hypotheses failed.** This seems like a strange
thing to volunteer, but it tells a prospective supervisor that you test your own
ideas rather than defend them, which is difficult to demonstrate any other way.

**It asks for aggregate data only.** Requesting individual-level records
triggers ethics review and a long approval process. Aggregate life tables are a
much smaller request and are sufficient for the analysis.

**It gives a specific reason why this Unit matters.** Sweden is a poor
comparator for The Gambia and MRCG holds a good one. That is an argument about
the data rather than a compliment.

**It states the bound rather than the headline number.** The email says 1.6 to
2.9, matching the paper. Quoting the 2.90 figure alone would be a stronger
claim than the evidence supports, and a reader who checks the draft would notice
the discrepancy immediately.
