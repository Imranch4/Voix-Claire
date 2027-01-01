# Voix Claire: an agent that investigates user satisfaction

[Version française](README.md)

**Goal:** go from thousands of public comments to a probable cause, an action, then evidence of whether the action worked.

1. **Alert**: a fast-growing problem is flagged in the week it happens.
2. **Investigation agent**: an AI runs the "5 whys". Each "why" needs evidence (an SQL query or 3 quoted comments). Without evidence, it stops and says what is missing.
3. **Impact measurement**: compare before and after a change, and also against similar services that did not change.

The agent suggests a **probable** cause. Only a check in the field (Gemba) can confirm it.

## Demo

▶️ **[90-second video, no sound, in French](docs/captures/demo_90s.mp4)**

![Investigation page](docs/captures/2_enquete.png)

## Results

**All 15 checked pieces of evidence are sound, the alert spots a problem in the week it grows, and the agent avoided 5 traps out of 5.**

| Question | Target | Result | Met? |
|---|---|---|---|
| Is the evidence kept by the agent sound? | 80% | 15 out of 15, judged by one person | yes |
| Does the agent hold back when there is no evidence? | 5 out of 5 | 4 out of 5 | almost |
| Does the alert come 14 days before the peak? | 14 days | 0 days: it sees the peak in the same week | no |
| How many false alerts? | 1 in 3 at most | 22 out of 63 (34.9%) | almost |
| Is the classification good? | F1 ≥ 0.70 | compared with automatic labels | to be verified |

**What I learned:**

- **The agent usually stops when evidence is missing.** Comments say what the user sees, not what happens on the server. On 20 randomly drawn alerts, it established no cause, and 9 investigations have no proven "why".
- **Control services prevent a wrong conclusion.** At CAF (the French family benefits agency), login comments fell by 42% after a verification code was introduced. Against control services, the effect is no longer visible: the result is inconclusive.

## Data

Source: [experiences shared by users](https://www.data.gouv.fr/datasets/liste-des-experiences-partagees-par-les-usagers), Services Publics+ programme (DITP), version of 25 December 2026, [Licence Ouverte 2.0](https://www.etalab.gouv.fr/licence-ouverte-open-licence). The file holds 176,449 comments and is not copied here: a script downloads it.

- These are **users of public services**, not employees rating their IT. The data stands in for an IT satisfaction survey.
- People who post a comment **do not represent all users**. Read results as "X% of published comments".
- The evidence was judged by one person who already knew the project, on 15 cases.
- Names, emails, phone numbers and other identifiers are masked before anything is sent to an online AI. A rare first name can still get through.

## Next steps

Have the 200 automatic labels reviewed by a person, and compute the alert every day over a rolling 7 days. Details are in [Périmètre et suite](docs/perimetre.md), in French.

## Tools

Python, PostgreSQL with pgvector, scikit-learn, LangGraph, Groq (free tier), Langfuse, Power BI, GitHub Actions. Setup steps are in the [French README](README.md); the detailed pages in `docs/` are in French.

## Disclaimer

Personal project. It has **no official link** with Services Publics+. Trademarks belong to their owners.

## License

Code: [MIT](LICENSE). Data keeps its own license (Licence Ouverte 2.0).
