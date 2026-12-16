# Shiftleaf

Download **index.html** and open it locally. No installation or network connection is needed. Entries live in the current page. Clear your plan before sharing a device. Printed copies contain your entries.

![Design studio moves to the library while the sketchbook stays on the list](compare.png)

## Reproduce the room-only example

1. Start a blank card for Cartography. Enter the original start time of 08:15, room Annex C and item Paper map.
2. Link the time and item using their Same checkboxes. Change the room to Hall D. Enter 10 minutes of travel.
3. Make the card. Check for one change, two unchanged details, Find Hall D and then Leave by 08:05.
4. Edit the original time to 08:30 while linked. The updated time should follow. Make the card again and expect an 08:20 departure.

[Linked fields](linked.png) · [Mobile checklist](mobile.png)

## Check a travel-only update

Keep all three class details linked at 08:15, Annex C, Paper map. With ten minutes of travel the card shows 08:05. Change just the estimate to 25 minutes and the departure moves to 07:50. The count remains zero and there is no checklist. A trip that starts before midnight is marked as the day before. Print the card to keep the estimate alongside the unchanged details.

The count covers class details only. The card uses the travel time you supply, not a route estimate. This update also associates the count and card contents with the focused heading, and each step with its progress and hint. The screenshots and original editor comparison below predate this update.

## Check a pasted label

Enter the same start time twice, use “Hall D” and “Hall  D” (two spaces in the update) for the room, and use the same item. Expect no checklist. Change D to E and expect a room step plus departure. Open Edit plans to see the original spacing.

Room and item comparisons use Unicode NFC, treating composed and decomposed letters alike. Runs of spaces, tabs and nonbreaking spaces count as one space. Case, accents and numbers still matter. Use explicit names if spacing encodes a meaningful distinction. This check cannot resolve aliases or spelling errors.

## Comparison protocol

Use the original values in step 1. For each changed detail substitute 08:35, Hall D or Blue folder. Supply all six values in the previous editor. In the new editor supply both versions of changed details and explicitly link unchanged ones. Ignore the common subject and travel fields. Count a pasted value as one entry. One field entry or checkbox selection counts as one operation, regardless of keystrokes.

| Changed | Original editor entries | New entries | Same selections | Card and checklist match |
|---|---:|---:|---:|---|
| None | 6 | 3 | 3 | Yes |
| Item | 6 | 4 | 2 | Yes |
| Room | 6 | 4 | 2 | Yes |
| Room, Item | 6 | 5 | 1 | Yes |
| Time | 6 | 4 | 2 | Yes |
| Time, Item | 6 | 5 | 1 | Yes |
| Time, Room | 6 | 5 | 1 | Yes |
| Time, Room, Item | 6 | 6 | 0 | Yes |
| Total | 48 | 36 | 12 | 8 of 8 |

Both scripts used 48 operations. An idealized duplicate-all alternative would take 44 operations (24 originals, eight copy commands, 12 edits). That alternative is a calculation. Only the two actual editors were exercised in Chrome. These synthetic scenarios give no estimate of student performance or how often each change occurs.

The design draws on W3C guidance on [avoiding copying](https://www.w3.org/WAI/WCAG2/supplemental/patterns/o6p05-low-cognition/) and [step-by-step instructions](https://www.w3.org/WAI/WCAG2/supplemental/patterns/o4p07-step-instructions/). Accessibility conformance and student outcomes remain unverified. Use confirmed same-day class details and your own travel estimate. The tool cannot interpret notices or verify routes.

## Build and testing

HTML, CSS and JavaScript in one file. OpenAI Codex generated the implementation, tests and text under participant direction. Chrome, Playwright, Python and PyMuPDF were used for checks including keyboard controls, offline layouts, clock arithmetic and example A4 and Letter output. The three screenshots show the running app with fictional data.

## Why the travel field uses a numeric keyboard with a text input

In the earlier build, inserting `1:05` via Playwright produced 105 minutes in Chromium and WebKit. The field now preserves the colon and asks for whole minutes. It makes no assumption about whether the student meant a clock time or a duration. For one hour and five minutes enter 65. A numeric keyboard is a hint to the device.

Run `python3 -B duration_check.py` with Playwright, Chromium and WebKit installed. This tests synthetic text insertion, validation, correction and checklist state. It does not test a physical keyboard, clipboard or screen reader.
