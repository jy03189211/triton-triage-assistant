# triton-triage-assistant
triton-triage-assistant
Triage a Meltwater Intercom Tracker and create linked TRITON + Eng Jira tickets. Classifies the case as 
<br> (a) premium/licensed content — reroute to Content Engineering; 
<br> (b) self-resolvable request — match assets/Requests Playbook.csv, no ticket; or 
<br> (c) defect — Transient vs Reproducible, ticket-quality-eval gate, route via assets/Eng team routing.csv, then create and link a TRITON ticket and an eng ticket.
