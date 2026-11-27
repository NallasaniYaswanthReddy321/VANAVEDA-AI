# Botanical and Biotechnical Review — Evidence, Testing and Approval Policy

## 1. Current validation status — read before publishing

**This project package has not been certified, clinically validated, or scientifically approved by a biotechnology laboratory, botanical institute, medical college, regulator, or clinical-trial authority.** No laboratory reports, signed expert assessments, validated assay results, or clinical-trial documents were supplied with the source ZIP. Therefore, Vana Veda AI must not state that all plant-condition associations or remedies are scientifically proven by biotechnology labs.

The software's source code can be checked for syntax and tested for software behavior. That is a different activity from validating botanical identity, pharmacological activity, safety, or clinical effectiveness. Passing a Python/JavaScript syntax check does not prove that a plant is safe or effective.

## 2. What different kinds of evidence can establish

| Evidence activity | What it can support | What it cannot establish by itself |
|---|---|---|
| Botanical/taxonomic identification | Whether a specimen is consistent with a named species, when performed by a qualified taxonomist using documented methods. | Whether the plant treats a human disease. |
| Herbarium voucher and DNA barcoding | Species identity or genetic similarity, subject to specimen quality and method limitations. | Clinical effectiveness or safe dosage. |
| Phytochemical screening | Presence/absence or approximate levels of selected chemical constituents using specified assays. | That the whole plant is effective in people or safe to consume. |
| In-vitro laboratory assay | Activity in a defined test system under specified conditions. | Human benefit, appropriate dose, absorption, long-term safety or clinical outcomes. |
| Animal/preclinical study | Preliminary biological or toxicological findings in the tested model. | Proof of benefit or safety in humans. |
| Human clinical study | Outcomes for the studied intervention, population, dose, comparator and endpoints, subject to study quality. | Universal effectiveness across all people, products, preparations or conditions. |
| Systematic review / clinical guideline | Synthesis of available evidence and recommendations within stated scope. | Proof beyond the quality and limits of the underlying evidence. |

A biotechnology laboratory may perform identity or chemical tests, but a lab certificate is not automatically a clinical efficacy certificate. Claims about treating human conditions require appropriate clinical evidence and qualified clinical review.

## 3. Required review workflow before a record is marked “verified”

1. **Species identity review:** confirm accepted scientific name, synonyms, plant family, plant part and voucher/specimen reference with a qualified botanist or taxonomist.
2. **Image verification:** ensure the image depicts the named species; record photographer/source, license and attribution.
3. **Source review:** collect authoritative botanical references and peer-reviewed literature; record DOI, PMID, report number or stable URL and access date where available.
4. **Evidence classification:** classify each statement as traditional-use documentation, in-vitro, animal/preclinical, observational human, controlled clinical trial, systematic review or guideline.
5. **Safety review:** obtain review by a qualified clinician/pharmacist/toxicologist for contraindications, interactions, allergy risks, pregnancy/lactation cautions and referral language.
6. **Language review:** have health-related translations checked by a fluent reviewer; machine translation alone is not approval.
7. **Laboratory work, if relevant:** use a competent, appropriately accredited laboratory for the specific test; retain signed report, methods, sample chain-of-custody, reference standard, uncertainty and limitations.
8. **Clinical review, if making clinical claims:** confirm applicable ethics approval, trial registration, protocol, population, outcomes, adverse events and peer-reviewed reporting. Obtain regulatory/legal review as required in the jurisdiction.
9. **Independent approval:** record reviewer identity, qualifications, organization, date, scope, conflicts of interest and approval decision.
10. **Publication and re-review:** publish only claims within the evidence scope; set a review date and withdraw or correct entries when evidence changes.

## 4. Recommended record fields

Each plant profile should carry:

- `record_id`, common name, accepted scientific name, synonyms, family, plant part and region.
- `identity_status`: unreviewed / taxonomist-reviewed / identity uncertain.
- `evidence_status`: traditional-use-only / preclinical / human observational / clinical evidence reviewed / no adequate evidence.
- `evidence_summary`: a neutral description limited to what the sources show.
- `references`: source title, authors, journal/institution, year, DOI/PMID/report number, URL and access date.
- `lab_test`: laboratory name, accreditation scope, report ID, sample ID, test method, date, result, uncertainty and limitations (only when a real report exists).
- `clinical_review`: reviewer role/qualification, review date, scope and outcome (only when documented).
- `safety_notes`: known or suspected risks, interactions, contraindications and referral guidance.
- `image_source`, license, attribution and species-image verification status.
- `review_status`: draft / pending botanical review / pending safety review / approved for educational display / withdrawn.
- `review_history`: who changed what, when and why.

Never populate laboratory, reviewer, accreditation, report number or approval fields with invented details. “Not supplied” or “not reviewed” is the correct value until documentary evidence is received.

## 5. Required wording inside the application

Use wording such as:

> Educational botanical information. This plant-topic association is not proof of clinical effectiveness. The entry has not been independently validated by a biotechnology laboratory or clinical trial unless a linked report explicitly documents that review. Do not use this information to diagnose or treat a condition.

For entries that have completed a defined review, state the exact scope, for example: “Species identity reviewed by [qualified reviewer/organization] on [date]” or “Phytochemical assay reported by [laboratory] under report [ID] on [date].” Do not turn a narrow identity or chemical assay into a claim that the plant treats a disease.

## 6. Starter condition-to-plant list — pending review

The following associations were requested for the project catalogue. They are **unverified educational associations**, not laboratory-proven or clinically established treatments:

| Search topic | Plant names requested | Required caution |
|---|---|---|
| Fever | Feverfew | Do not represent as a proven fever treatment. |
| Leg pain | Ginger, turmeric | Leg pain has many causes; avoid implying a diagnosis or treatment. |
| Piles / haemorrhoids | Radish, papaya | No treatment claim without appropriate evidence and clinical review. |
| Sinusitis | Leucas aspera | Do not imply efficacy for sinus infection or replace medical assessment. |
| Low blood pressure | Tulsi | Low blood pressure can be urgent; no self-treatment recommendation. |
| Depression | Aloe vera, jasmine | Do not suggest these as depression treatment; encourage qualified mental-health care. |
| Bad breath | Lemon | Persistent bad breath may have dental or medical causes; avoid unverified treatment advice. |

## 7. External laboratory review report template

Complete this only with the laboratory or expert who actually performed the work:

- Organization / laboratory legal name:
- Accreditation body and certificate number (if applicable):
- Scope of accreditation relevant to this test:
- Authorized signatory and qualification:
- Sample name, plant part, source and unique sample ID:
- Botanical identification method and reference specimen:
- Test objective and protocol / method reference:
- Equipment, reference standards and quality controls:
- Test dates and report issue date:
- Results with units, uncertainty and limitations:
- Whether the result is identity, composition, safety, preclinical or clinical evidence:
- Explicit statement of what the test does not establish:
- Report number and verifiable contact / report link:
- Reviewer decision and date:

Attach the original signed report to the project records. Do not reproduce a laboratory logo, signature or accreditation mark without authorization.

## 8. Software validation versus scientific validation

Software checks may include Python compilation, JavaScript syntax checks, route tests, database tests, accessibility checks and browser-based user-journey tests. These checks can support a statement such as “software syntax checks passed” or “the tested user flows passed in the stated environment.” They do not support “all botanical information is scientifically proven.”

Before a public launch, complete both separate tracks:

- **Software QA:** syntax, functionality, security, accessibility, privacy and deployment testing.
- **Scientific/editorial QA:** botanical identity, source quality, evidence grading, safety review, translation review and documented expert/laboratory work where appropriate.

## 9. Project publication status

Until genuine signed review documents are added, mark the catalogue and project as:

**“Educational prototype — botanical records pending independent expert review; no blanket biotechnology-laboratory or clinical validation claimed.”**


## Tulsi preparation note added to the website output

The Tulsi (<em>Ocimum tenuiflorum</em>) profile now displays a separate **Traditional preparation notes** field containing the user-submitted description: boiling 5–6 fresh leaves in a cup of water for 5 minutes, straining, drinking as tea 2–3 times daily, and optionally adding honey. This is explicitly labelled unverified and for cultural/educational reference only. The project has not established that frequency as safe or effective, and it must not be presented as a treatment for low blood pressure or any other condition. Users are directed to qualified medical advice, especially where medicines, pregnancy, breastfeeding or children are involved.

This text is not a laboratory finding, dosage recommendation, clinical guideline or proof of efficacy. No laboratory certification is claimed.
