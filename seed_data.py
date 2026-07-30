"""
Seed objections curated from real Render discovery-call transcripts.

Each entry:
  category        - grouping shown to the rep before they answer
  customer_quote  - what the prospect actually said (verbatim or lightly trimmed)
  context         - the situation the rep is being dropped into
  coaching_notes  - how the real Render rep(s) actually handled it on the call;
                    this is what the LLM grader uses as its rubric
  source          - transcript + speaker, for traceability
"""

OBJECTIONS = [
    {
        "category": "Migration Risk",
        "customer_quote": (
            "The most complicated thing from our side is definitely doing this "
            "without any outages, moving over all the data in as fast as possible "
            "ways, so we don't have to have any maintenance time ideally."
        ),
        "context": (
            "A Heroku customer running Ruby on Rails with a 119GB Postgres database "
            "is early in a discovery call. They've been burned by a bad DNS outage "
            "before and are anxious about downtime during the database cutover."
        ),
        "coaching_notes": (
            "A strong answer should: (1) name a concrete mechanism, not just reassurance - "
            "e.g. streaming Heroku's WAL/base backup into S3 and replaying it into Render "
            "Postgres so the target stays a few minutes behind the source; (2) describe the "
            "cutover itself as short and bounded - stop writes, promote the Render database, "
            "resume writes, typically 5-7 minutes and rarely up to ~30; (3) mention giving the "
            "customer a standalone copy of the replica beforehand to verify indexes/queries "
            "without touching the real cutover; (4) proactively flag practical constraints "
            "(WAL export windows expire in ~2-4 weeks, and a maintenance-window failover on "
            "the source database can interrupt the export and require restarting it)."
        ),
        "source": "CoCoach transcript - Frederik, 3:19 & Alexander, 20:33",
    },
    {
        "category": "Pricing & Contracts",
        "customer_quote": (
            "We have specifically avoided all talks with their enterprise department "
            "because we honestly for years have been sick of them... the whole point "
            "of having the private networking feature as a sort of premium thing is "
            "absurd."
        ),
        "context": (
            "A prospective customer on Heroku's pay-as-you-go plan (no enterprise "
            "contract) is venting about Heroku gating basic capabilities like private "
            "networking behind expensive premium tiers or enterprise contracts."
        ),
        "coaching_notes": (
            "A strong answer should: (1) validate the frustration without trashing the "
            "competitor gratuitously; (2) be specific that private networking and "
            "autoscaling are included by default on Render even on the smallest paid "
            "compute plans (as low as $7/mo), not gated behind a premium tier; (3) clarify "
            "that Render's default model is usage-based/pay-as-you-go, and an enterprise "
            "contract is only needed for things like custom instance sizing or dedicated "
            "support SLAs - not for baseline features; (4) avoid overpromising or making "
            "the pricing sound too good to be verified - offer to run an actual invoice-based "
            "cost comparison."
        ),
        "source": "CoCoach transcript - Frederik & Prem, 13:34-15:45",
    },
    {
        "category": "Feature Gap",
        "customer_quote": (
            "Well, it is, it does support high availability? When is, what's the "
            "timeline of that?"
        ),
        "context": (
            "Mid-migration-planning call. The customer just learned Render's Redis "
            "offering doesn't yet support HA the way their current Heroku Redis "
            "(Premium 5) plan does, and they depend on it for background job queuing "
            "via Sidekiq."
        ),
        "coaching_notes": (
            "A strong answer should: (1) be transparent about the current gap rather "
            "than deflecting - don't pretend HA exists; (2) give a real timeline (roadmap "
            "item, targeted for H2/after summer) instead of a vague 'soon'; (3) reduce the "
            "stakes of the gap with a fair, honest comparison (e.g. Heroku's own multi-tenant "
            "Redis may not truly offer HA either); (4) look for a way to de-risk the concrete "
            "customer impact - e.g. if they're already planning to move persistent job data out "
            "of Redis and into Postgres, note that this would remove the dependency on Redis HA "
            "entirely."
        ),
        "source": "CoCoach transcript - Frederik & Prem, 26:45-27:46",
    },
    {
        "category": "Feature Gap",
        "customer_quote": (
            "It's not a hard requirement per se... but it's just a feature that Heroku "
            "supports. Not necessarily that we need it, but it's a nice thing to have to "
            "be able to just spin off a branch and try it out."
        ),
        "context": (
            "Customer is describing Heroku Review Apps and asking whether Render has an "
            "equivalent workflow for spinning up a temporary, production-like environment "
            "per branch/PR."
        ),
        "coaching_notes": (
            "A strong answer should: (1) confirm Render supports this and name the two "
            "concrete mechanisms - Service Previews (a lightweight per-PR copy of a single "
            "service, torn down when the PR closes) and full Preview Environments (a "
            "Blueprint/IaC-driven copy of the entire multi-service stack, useful when testing "
            "things like database migrations); (2) help the customer map their actual use case "
            "to the right one instead of assuming they need the heavier option; (3) explain the "
            "trigger mechanism (automatic per-PR, or a manual trigger via a commit message "
            "convention) so they know how much control they have."
        ),
        "source": "CoCoach transcript - Frederik & Alexander, 9:23-13:29",
    },
    {
        "category": "Commitment / Budget",
        "customer_quote": (
            "We don't want to take something we haven't earned... it's hard because we "
            "don't have the actual numbers to be able to project right now."
        ),
        "context": (
            "A Chief of Staff handling procurement for an early-stage AI company is being "
            "asked to sign an annual enterprise support contract, but the company has less "
            "than a week of usage data on the platform and is wary of over-committing to a "
            "spend level they can't yet justify to leadership."
        ),
        "coaching_notes": (
            "A strong answer should: (1) not pressure the customer into a number they can't "
            "back up; (2) separate the two decisions - enterprise support (needed regardless "
            "of compute volume) vs. a compute spend commitment (which should wait for real "
            "usage data); (3) propose a concrete, bounded next step - e.g. revisit and "
            "consolidate into a discounted contract once a week or two of real usage data "
            "exists; (4) offer to build multiple spend scenarios/projections the customer can "
            "bring to their own leadership, rather than asking them to commit on the spot; "
            "(5) explicitly acknowledge the customer's risk (overcommitting and getting "
            "'screwed' like with other vendors) to build trust."
        ),
        "source": "Fundamental Research Labs transcript - Edem & Prem, 19:10-24:22",
    },
    {
        "category": "Commitment / Budget",
        "customer_quote": (
            "Does that mean that the invoice will reflect our current usage? Or is there "
            "something - is there like another agreement that we have to sign before we "
            "proceed going forward?"
        ),
        "context": (
            "Early in a call, a new procurement contact is nervous that using autoscaling "
            "might silently commit them to a contract or unexpected charges without them "
            "having agreed to anything."
        ),
        "coaching_notes": (
            "A strong answer should: (1) directly reassure that nothing changes automatically "
            "and there's no hidden agreement triggered by usage; (2) clarify billing is based "
            "on actual compute usage, visible in the dashboard, with no special contract needed "
            "to use standard features; (3) be precise about what a contract *does* unlock "
            "(e.g. custom instance plans, enterprise support features) so the customer has an "
            "accurate mental model instead of vague reassurance."
        ),
        "source": "Fundamental Research Labs transcript - Edem & Prem, 8:58-10:15",
    },
    {
        "category": "Technical Fit",
        "customer_quote": (
            "We have used hirefire with Heroku, we haven't found it that effective "
            "because of the kind of response time is quite slow on it. So generally, "
            "by the time the scaling has scaled, it's kind of done."
        ),
        "context": (
            "A customer with a compute-heavy, bursty rendering workload (headless-browser "
            "PDF generation) explains that their current autoscaling setup reacts too slowly "
            "to load spikes, and scaling on CPU/memory alone hasn't solved it."
        ),
        "coaching_notes": (
            "A strong answer should: (1) accurately describe what Render supports today "
            "(CPU and memory-based autoscaling) without overclaiming; (2) be upfront about "
            "the roadmap for additional scaling triggers (concurrent requests, response time) "
            "rather than promising they exist now; (3) ask a clarifying follow-up about what "
            "they actually scale on today (here: response time) so the answer is tailored, not "
            "generic; (4) avoid dismissing the customer's real pain point just because there "
            "isn't a perfect solution yet."
        ),
        "source": "Wonderbly transcript - Stephen & Prem, 12:35-13:49",
    },
    {
        "category": "Technical Fit",
        "customer_quote": (
            "Currently, most of the applications drain into Mezmo. I also saw one when "
            "working on this last week is that you don't necessarily recommend that for "
            "your observability."
        ),
        "context": (
            "Customer currently exports logs to a few different observability tools "
            "(Mezmo, Bugsnag, New Relic) on Heroku and is unsure how well those integrate "
            "with Render, especially since they noticed Render doesn't favor one of them."
        ),
        "coaching_notes": (
            "A strong answer should: (1) not just say 'it'll work' - name the actual "
            "recommended path (an OpenTelemetry exporter/collector) for consolidating "
            "multiple log/metrics destinations; (2) ask whether the need is log export, "
            "metrics export, or both, since the right setup differs; (3) offer concrete "
            "next-step help - diagramming the setup with the customer, and building missing "
            "connectors together if something isn't supported yet - rather than leaving them "
            "to figure it out alone."
        ),
        "source": "Wonderbly transcript - Stephen & Prem, 13:49-14:54",
    },
    {
        "category": "Competitive / Status Quo",
        "customer_quote": (
            "No customers really care how we host our stuff. So that's where we want to "
            "spend the least amount of time. We don't get points for it."
        ),
        "context": (
            "A founder explains why they've stayed on Heroku for 7 years despite knowing "
            "about Render for a while - they don't want to spend engineering time on "
            "infrastructure and were only forced to look elsewhere after repeated outages."
        ),
        "coaching_notes": (
            "This is less a hard objection than a values statement the rep should validate "
            "and use. A strong answer should: (1) affirm that this is exactly Render's pitch - "
            "reducing time spent on infra/devops so the team can focus on product; (2) avoid "
            "generic platform-selling and instead map that value to their concrete pain points "
            "already mentioned (outages, wanting a fast/low-risk migration); (3) use it as a "
            "segue to concrete next steps (service mapping, pricing translation, migration plan) "
            "rather than an abstract pitch."
        ),
        "source": "CoCoach transcript - Frederik, 3:19",
    },
]
