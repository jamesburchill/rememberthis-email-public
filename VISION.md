# Purpose

Schedule reminders from your own messages and revise them without losing the due date. The operator should be able to inspect, change and recover the workflow without depending on a hosted product account.

## 1.0.0-rc.4 · Resuming the original AI logic

This release resumes the preliminary logic developed for RememberThis.Email before the public editions. The first public releases emphasized a model-free demonstration. In a normal workspace, AI once again performs the interpretation. The model reads the whole message and identifies what needs attention, including multiple events and relative cutoffs. The scheduler validates dates, applies time zones and queues alerts. Conflicting or missing dates can go to clarification.

Local inference is the default. You can select a compatible cloud model without changing the code or choose a limited manual mode. The synthetic demo remains model-free.
