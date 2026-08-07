# Email to MRC Unit The Gambia — draft

**Status: DRAFT. Not sent. Read it, change anything that doesn't sound like you,
then send it yourself.**

## Before you send

1. **Find a named person.** Do not send this to a generic info@ address — it will
   sit in a queue. Look for someone in the Population Health / Epidemiology
   theme, or whoever is listed on the Farafenni or Basse HDSS cohort profile
   papers. A named recipient with a matching research interest is the whole
   difference between a reply and silence.
2. **Attach the PDF** (`paper/gambia-mortality-uncertainty.pdf`) — not a link to
   the repo alone. People read attachments; they rarely click through to GitHub
   on a first email.
3. **Send from your university address** (`abalisa@st.knust.edu.gh`), not a
   personal one.
4. **Send Tuesday–Thursday morning.** Monday is inbox triage, Friday gets lost.
5. **One follow-up only,** after ten working days. Then leave it.

Replace `[NAME]` and check the two bracketed spots before sending.

---

**Subject:** Gambian mortality data for validating a forecasting result — BSc Statistics student, KNUST

---

Dear Dr [NAME],

I am a Gambian student in the third year of a BSc in Statistics at KNUST in
Ghana. I have been working on an independent research project on mortality
forecasting for The Gambia, and I have reached a result that I cannot properly
validate without directly observed mortality data. The Farafenni and Basse
surveillance systems are the obvious source, which is why I am writing to you.

The short version of the finding. Standard mortality models applied to The
Gambia produce prediction intervals that are far too narrow — for life
expectancy in 2074, three separate methods give a range three to five years
wide, against about twenty years from the UN's own probabilistic projection. I
tested the obvious explanations and they failed: different WPP revisions agree
closely with each other, and the Lee-Carter drift is stable within its own
standard error. What does explain it is the innovation variance. Fitting the
same model to thirty countries, those with complete civil registration have a
median innovation standard deviation of 2.95, and those without have 1.02. The
Gambia sits at 1.02. Reconstruction — interpolating sparse survey and census
observations through model life tables — removes the very shocks that this
parameter is supposed to measure, so every interval built on it is too narrow.

The limitation is that I am currently inferring what The Gambia's volatility
*should* be by borrowing from countries like Sweden and Japan, which differ from
The Gambia in almost every respect that might matter. Farafenni, running since
1981, and Basse, since 2007, are directly observed Gambian mortality. They would
let me estimate that parameter for The Gambia itself rather than importing it
from a population nothing like ours, which would turn the weakest part of the
argument into its strongest.

What I am asking about, in order of how much it would help:

1. Whether there is a route — a student attachment, a supervised project, or a
   data-sharing agreement — through which I could work with published or
   aggregate life-table data from the two sites. I do not need individual-level
   records; period life tables or age-specific death rates by year would be
   enough.
2. Whether anyone at the Unit would be willing to advise on or co-author this
   work. I am aware that a single-authored undergraduate submission is at a
   considerable disadvantage in peer review, and more importantly that I would
   benefit from someone who knows this data far better than I do telling me
   where I am wrong.
3. If neither is possible, whether you could point me to the published life
   tables from the sites that I could digitise myself. Even that would improve
   the paper substantially.

Everything I have done is public and reproducible. The code is at
<https://github.com/Balisa50/gambia-population-projection>; every number in the
draft is produced by a script in it, from data downloaded at a pinned commit, so
anything I claim can be checked directly. I have attached the current draft.

I should be honest that this began as a self-directed project and that my first
two hypotheses were both wrong. I am sending it anyway because I think the
question matters for The Gambia specifically: population and mortality
projections feed into planning for schools, clinics and pensions, and at the
moment those projections come with confidence intervals that I believe are
substantially too narrow, in a country where the data to check them barely
exists.

Thank you for your time.

Yours sincerely,

Abdoulie Balisa
BSc Statistics, Kwame Nkrumah University of Science and Technology
abalisa@st.knust.edu.gh
[phone number]
<https://github.com/Balisa50/gambia-population-projection>

---

## Why it is written this way

- **The finding comes before the ask.** They can tell in two paragraphs whether
  this is worth their time. Most student emails make the reader wait.
- **The ask is graduated.** Three options, descending in cost to them. A person
  who cannot do (1) can still do (3), and now there is an easy way to say
  something useful instead of nothing.
- **It says the first two hypotheses failed.** Counter-intuitive, but it signals
  you test your own ideas rather than defend them, which is the single most
  useful thing a potential supervisor can learn about you.
- **It does not ask for individual-level data.** Requesting microdata triggers
  ethics review and a long process. Aggregate life tables are a far smaller ask
  and are enough for what you need.
- **It gives a concrete reason why *they* matter** — Sweden is a bad comparator
  for The Gambia, and they hold the good one. That is a real argument, not
  flattery.
