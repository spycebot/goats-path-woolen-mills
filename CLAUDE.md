# Claude Instructions for GoatsPathWoollenMills.com E-commerce Integration 

05 DEC 2026 

## Project Summary

This project will implement E-commerce integration on the own website https://goatspathwoollenmills.com , in the form of API integration with own SumUp account. The project goal is to enable the conduct of e-commerce transactions of packaged wool and crafted wollen garments, fully leveraging the SumUp transaction API. 


### Problem Statement

Taking credit card payments on a trusted Internet platform is problematic for several reasons: (1) There are many payment brokers on offer, with a non-zero number being either fraudulent or implementing sub-standard security. (2) Friction at the moment of payment will lead dropped sessions. (3) Online purchase transactions must provide sufficient official record (i.e. "paper trail") for legal, accountancy, and and point-of-pride implications.


### Proposed Solution

To address the above described problems,, we propose the current embodiment of the own web based site `https://goatspathwollenmils.com` integrated with the SumUp API for the own SumUp account.


### Project Plan

The project plan input is provided here is summary form as the **Project Road Map**

Maintain the developer / coding agents understanding of the project plan in the **Project Plan** document under the project documentation folder: `docs/project-plan.md`.


### Project Road Map and Proposed Sprints

The project roadmap is a high level summary of the project plan. Create, update and main the **Project Road Map** in the top-level README file under its own header.

The architect and project manager have reckoned the following sprint roadmap. However, once this project is initiated, evaluating, confirming and agreeing on the sprint roadmap is the first order of business.

Sprint 0: Security Baseline and Documentation

Sprint 1: Platform Groundwork and Initial Test Suite

Sprint 2: Review and evaluation of present public facing user interface.

Sprint 3: Database and wiring to front-end

Sprint 4: Product Gallery

Sprint 5: Purchase transaction pages
1. Order confirmation
2. Payment execution
3. Transaction confirmation

Sprint 6: Admin Page (site wide overview and controls)

Sprint 7: Additional content pages

Sprint 8: Finalisation of legal pages: Terms and Conditions, Privacy Policy, Organisation Contact, Governing Law


### Design Guidelines

The design guideline input is provided under `docs/reference/` .

Maintain the developer / coding agents understanding of the design guidelines in the **Design Guidelines** document under the project documentation folder: `docs/design-guidelines.md`.


### Design Decisions

Tabulate and track all decisions made in the interactive development sessions, which are not already settled in the design documentation and project plans.

Maintain a table of the design decisions in the **Design Decisions** document under the project documentation folder: `docs/design-decisions.md`.


### Software Dependencies and Technical Stack

The software dependencies and technical ctack utilised by this project will be recorded in the functional document `requirements.txt` which resides in the top level of this project.


### Security Profile

This project will keep track of its own formal security documentation: threat model, controls, secrets, server hardening, and incident response,

The security summary will include details on how to report a vulnerability once discovered.

Maintain each of the prescribed documents under the project documentation folder: `docs/security`.

This folder is the system of record for InformationArbitrage.org's security posture. It is created in Sprint 0 and updated at the end of every sprint, per `docs/project-plan.md`.


#### Threat Model

Document each asset, trust boundary, attacker goal, and mitigation. Review the line items of the **Threat Model** during each sprint.

#### Server Hardening

The VPS baseline is as follows: 
- SSH keys only
- UFW scoped to Cloudflare ranges
- Unattended upgrades
- Service users
- Audit file permissions


#### Incident Response

Document the steps for a leaked key, abuse of the site, or an outage, including [the September 502 lessons], in the **Incident Response** document located at `docs\security\incident-response.md` . 


#### Controls

Document every control, where it is implemented, and the test that proves it, in the **Controls** document located at `docs/security/controls.md` .


#### Secrets

Maintain an inventory of credentials, where each lives, and how to rotate itin the **Secrets** document located at `docs\security/secrets.md` . 


### Test Suite

The test requirements input is provided [here](https://test-requirements)

Maintain the teset suite under the **Tests** folder `tests/`


### Conclusion

Upon conclusion, https://GoatsPathWoollenMills.com will be able to conduct e-commerce transactions of packaged wool and crafted wollen garments, fully leveraging the SumUp transaction API.
