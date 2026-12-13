# The hidden business of everyday things

Decision, 2026-12-13 snapshot: test an English-language consumer documentary
channel. Each film starts with an object or inconvenience anyone recognizes,
follows one payment the customer doesn't see, and shows how it changes their
choices. Aim at adults, not finance specialists. Identify the country and
period of each example; US evidence is not a worldwide claim.

## What we know about reach

[C1] Public Videos lists: [Technology Connections](https://www.youtube.com/@TechnologyConnections/videos),
[Practical Engineering](https://www.youtube.com/@PracticalEngineeringChannel/videos),
[Wendover](https://www.youtube.com/@Wendoverproductions/videos), [Modern MBA](https://www.youtube.com/@ModernMBA/videos),
[How Money Works](https://www.youtube.com/@HowMoneyWorks/videos), [The Plain Bagel](https://www.youtube.com/@ThePlainBagel/videos),
[Half as Interesting](https://www.youtube.com/@HalfasInteresting/videos), [CNBC](https://www.youtube.com/@CNBC/videos),
[Climate Town](https://www.youtube.com/@ClimateTown/videos), [Answer in Progress](https://www.youtube.com/@AnswerinProgress/videos),
[PolyMatter](https://www.youtube.com/@PolyMatter/videos), [Big Clive](https://www.youtube.com/@bigclivedotcom/videos).
572 entries, 561 eligible, 445 ranked, 57 at least twice baseline. Of 561,
only 160 are 5-15 minutes. Excluded a wrong CompanyMan handle, an unavailable
WSJ handle and Business Insider with too few usable comparisons. This is
a channel comparison, not manual classification of every subject. No sports
channel was selected. Incidental sports uploads aren't commissioning leads.

| Reference | Median views | Videos at 1M / eligible | Use |
|---|---:|---:|---|
| Technology Connections | 2.10M | 46/48 | Everyday object |
| Practical Engineering | 1.25M | 34/48 | Demonstrate mechanisms |
| Wendover | 1.20M | 34/48 | Follow the supply chain |
| How Money Works | 844k | 21/48 | Economic stakes |
| Modern MBA | 476k | 6/48 | Show who makes money |
| Half as Interesting | 428k | 5/48 | Short explanation |
| The Plain Bagel | 286k | 2/46 | Finance comparison |
| Big Clive | 98.5k | 0/48 | Counterexample: hardware alone isn't enough |

Method: first 48 public listings per tab or fewer when unavailable, usable
duration >=300 seconds and positive public count. Use `tools/outliers.py`
on `research/economics/sample` to reproduce ranked.csv. Denominator: median
of 8-12 next older videos within half to double the runtime on the same
channel. Dates inferred by the downloader are approximate. Absolute counts
are rounded and not age-normalized. These are established publishers, not
new-channel expectations. A title change, audience, age or distribution
could explain a difference. No subscriber demographics, CTR or ad rates.

Promising adjacencies: a battery indicator (3.19x), an airline booking
site (9.44x), retail assortment (6.52x), disappearing buffets (3.27x).
Counterexamples: theater popcorn (0.43x), US airline service (0.53x).
These are not direct evidence for the remote pilot. The strongest rival is
engineering; test it when original mechanism footage and expertise are affordable.
Economic storytelling beats stock tips for our brief, not necessarily for RPM.

## What we know about earnings

[C2] [YouTube definitions](https://support.google.com/youtube/answer/9314357?hl=en):
CPM prices ad impressions before platform share. Long-form RPM uses all
views and post-share YouTube revenue, possibly including Premium and other
sources. Geography and season matter. Don't apply a second revenue split.

[C3] [Digiday](https://digiday.com/media/how-youtube-shorts-revenue-compares-to-long-form-video-revenue-for-creators/)
reported six creators averaging $3-$6 long-form RPM in February 2025.
Not a representative sample and not a measured rate for this concept.

[C4] [Mark Studios](https://www.markstudios.com/research/youtube-cpm-rpm)
compiled historical disclosed medians: tech $5.50 (3 creators), business
and creator education $8.44 (3), personal finance $10.96 (6). Different
years and self-selection make a precise niche ranking unreliable.

[C5] [Buffets](https://www.youtube.com/watch?v=PU1zr8ka-0s) and
[C6] [gyms](https://www.youtube.com/watch?v=IGZE7EhYsQo) both link to
NetSuite in Modern MBA descriptions. [C12] [An airline story](https://www.youtube.com/watch?v=7Tu8ZIbfLis)
promotes earplugs. [C11] [Tubefilter](https://www.tubefilter.com/2025/10/22/gospel-stats-youtube-sponsorship-landscape-report/)
reports 65,759 sponsored videos tracked in H1 2025. Commercial adjacency is
real; rates and deal availability are unknown. No sponsorship is in the forecast.
Don't sell approval over editorial conclusions to a company being investigated.

[C7] [YouTube monetization policy](https://support.google.com/youtube/answer/1311392?hl=en)
warns against mass-produced or repetitive material. Standardize verification,
not the story. A script needs original reporting, analysis or demonstration,
and an editorial review distinct from permission to use the assets.

## Pilot and falsification

[C8] [Roku FY2025 10-K](https://image.roku.com/bWFya2V0aW5n/Roku-2025-Form10-K.pdf)
printed p. 3: branded remote buttons are sold. Segment gross profit (loss),
in thousands: Devices -82,020; Platform 2,156,444. Not operating profit,
not the profit from buttons, and not a loss on every TV. [C9] [The Verge](https://www.theverge.com/2021/11/10/22773073/vizio-acr-advertising-inscape-data-privacy-q3-2021)
reported similar Vizio deals in 2021. [C10] [Walmart](https://corporate.walmart.com/news/2024/02/20/walmart-agrees-to-acquire-vizio-holding-corp-to-facilitate-accelerated-growth-of-walmart-connect-through-vizio-s-smartcast-operating-system)
described advertising opportunities in its February 2024 Vizio announcement.
The price of one button is unknown. Show how an app can skip the home screen.

Test three separate problems: remote buttons, supermarket shelf space,
airline pricing. Compare day 7 and day 28 views, retention at 30 seconds,
watch time, cost including labor and estimated revenue. Compare RPM only
for monetized windows. Pre-YPP advertising income assumption: zero.
After three, repeat a lane only if it has above-median day-28 reach and
retention, or a demonstrable positive contribution after costs. A new
channel with no clear win should test another batch, not scale on a spike.
At $3 RPM 100k views return $300 before expenses; at $6 they return $600.
At $10 RPM 25k views return only $250. Reach times RPM matters more than either alone.
