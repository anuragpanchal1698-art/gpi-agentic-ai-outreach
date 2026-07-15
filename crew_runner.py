import pandas as pd
import random
import argparse
from crewai import Crew
from tasks import calculate_priority, build_outreach_task, build_nurturing_task

def run_pipeline(csv_path="leads.csv", progress_callback=None):
    df = pd.read_csv(csv_path)
    results = []

    for _, lead in df.iterrows():
        lead = lead.to_dict()
        score, tier, reason = calculate_priority(lead)
        lead["priority_score"] = score
        lead["priority_tier"] = tier
        lead["priority_reason"] = reason
        lead["status"] = "Queued"
        lead["outreach_message"] = ""
        lead["followup_message"] = ""
        results.append(lead)

    df_sorted = pd.DataFrame(results).sort_values("priority_score", ascending=False).reset_index(drop=True)

    final_results = []
    total = len(df_sorted)
    for i, (_, lead) in enumerate(df_sorted.iterrows()):
        lead = lead.to_dict()

        if progress_callback:
            progress_callback(i, total, f"Writing outreach message for {lead['name']}...")

        o_task = build_outreach_task(lead)
        crew2 = Crew(agents=[o_task.agent], tasks=[o_task], verbose=False)
        lead["outreach_message"] = str(crew2.kickoff())
        lead["status"] = "Contacted"

        if progress_callback:
            progress_callback(i, total, f"Preparing follow-up for {lead['name']}...")

        responded = random.choice([True, False])
        n_task = build_nurturing_task(lead, responded)
        crew3 = Crew(agents=[n_task.agent], tasks=[n_task], verbose=False)
        lead["followup_message"] = str(crew3.kickoff())
        lead["status"] = "Enrolled" if responded else "Follow-up Sent"

        final_results.append(lead)
        print(f"Processed: {lead['name']} -> {lead['priority_tier']} -> {lead['status']}")

    return pd.DataFrame(final_results)

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default="leads.csv", help="Path to input leads CSV")
    args = parser.parse_args()

    df_result = run_pipeline(args.input)
    df_result.to_csv("leads_output.csv", index=False)
    print("\nPipeline complete. Results saved to leads_output.csv")