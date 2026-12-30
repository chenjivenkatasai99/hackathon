# BlindSpot

## Run
    pip install -r requirements.txt
    streamlit run app.py

## Pitch (2 minutes)
1. Problem: decisions overlook the needs of people absent from the data.
2. Demo: show the finding "70% support an app-based service".
3. Reveal: people without smartphones are 0% of the sample (example data).
4. Solution: gap detection, notes warnings, outreach plan, report with caveats.
5. Next: LLM-based notes analysis, Telugu interface, live Census data.

## Team (3 members)
- A: app demo
- B: data and gap logic
- C: pitch and Q&A

## Judges' Q&A
- How are gaps detected? A group below half its population share is "Underrepresented"; a group at 0% is "Missing". Notes are scanned for keywords.
- Limitations? This version uses no AI. Keywords can miss exclusions, and groups absent from the population file aren't checked.
- Is the sample data real? No, it was created for the demo.
