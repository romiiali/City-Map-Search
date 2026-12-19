from pathlib import Path
import csv, json
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.enums import TA_CENTER

root=Path(__file__).resolve().parents[1]; out=root/'experiments/results'
rows=list(csv.DictReader((out/'comparison.csv').open()))
local=list(csv.DictReader((out/'local_search_summary.csv').open()))
tuning=list(csv.DictReader((out/'hc_sa_tuning.csv').open()))
styles=getSampleStyleSheet()
styles['Normal'].fontName='Times-Roman'; styles['Normal'].fontSize=11; styles['Normal'].leading=14
styles['Title'].fontName='Times-Bold'; styles['Title'].fontSize=22; styles['Title'].leading=25
for key in ('Heading1','Heading2'):
 styles[key].fontName='Times-Bold'; styles[key].textColor=colors.HexColor('#19354a')
styles['Heading1'].fontSize=15
styles.add(ParagraphStyle(name='Caption2',fontName='Times-Italic',fontSize=9,leading=11,alignment=TA_CENTER))
story=[]
def p(t):story.append(Paragraph(t,styles['Normal']));story.append(Spacer(1,5))
def h(t):story.append(Paragraph(t,styles['Heading1']))
def title(t):story.append(Paragraph(t,styles['Title']))
def tab(data,widths):
 t=Table(data,colWidths=widths,repeatRows=1,hAlign='CENTER')
 t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#e2e8ee')),('FONTNAME',(0,0),(-1,0),'Times-Bold'),('FONTNAME',(0,1),(-1,-1),'Times-Roman'),('FONTSIZE',(0,0),(-1,-1),9),('LEADING',(0,0),(-1,-1),11),('ALIGN',(1,0),(-1,-1),'CENTER'),('TOPPADDING',(0,0),(-1,-1),5),('BOTTOMPADDING',(0,0),(-1,-1),5),('LINEBELOW',(0,0),(-1,0),0.7,colors.black),('LINEBELOW',(0,-1),(-1,-1),0.7,colors.black)]))
 story.extend([t,Spacer(1,7)])
def pic(name,w,hmax,cap):
 im=Image(str(out/name)); scale=min(w/im.imageWidth,hmax/im.imageHeight);im.drawWidth=im.imageWidth*scale;im.drawHeight=im.imageHeight*scale
 story.extend([im,Paragraph(cap,styles['Caption2']),Spacer(1,6)])
def page():story.append(PageBreak())
title('City Map Routing: Phase II')
p('<b>CSAI 301 — Artificial Intelligence | Team report draft</b>')
h('1. Problem and changes since Phase I')
p('Our goal is to find a valid route from one city to another while keeping the total road distance as small as possible. Each state is a city; an action moves to a neighboring city, and the new state is that neighbor. The step cost is the road distance. Roads work in both directions and remain fixed during the main experiment.')
p('The team retained its Phase I map of 2,000 cities, seed 42, with 3,767 roads. The reachable state count is 2,000, within the requested range. The start is City127 and the goal is City592. Previously, road distances were rounded to the nearest tenth. This created zero-cost roads and could make a road shorter than its straight-line distance. Phase II rounds upward to the next tenth. The minimum road cost is now 0.1. We reran all four uninformed methods on the corrected map.')
h('2. Heuristic design')
p('<b>h1: straight-line distance.</b> This is the Euclidean distance from the current city to the goal. The triangle inequality means that a sequence of roads cannot be shorter than this straight line. Each road is at least its Euclidean length, so h1 is admissible and consistent.')
p('<b>h2: minimum road cost × minimum estimated hops.</b> We divide the straight-line distance by the maximum Euclidean length of any road (4.948), round upward, and multiply by the cheapest road cost (0.1). Each route needs at least that many hops, so h2 never overestimates. Moving over one road can reduce the estimated hop count by at most one, which proves consistency because every road costs at least 0.1.')
p('At the start, h1 = 136.73 and h2 = 2.8. We checked all directed road connections and found no consistency violations for either heuristic. On this map h1 is at least as large as h2 at every city, so it gives A* more useful guidance.')
h('3. Informed search')
p('Greedy chooses the city with the smallest h(n), ignoring the distance already travelled. A* chooses the smallest g(n) + h(n). Both use a priority queue. A* is optimal with these consistent heuristics. Greedy is complete on this finite graph, but cannot guarantee the cheapest route.')
page()
h('4. Full algorithm comparison')
p('All methods used the same map. The eight graph-search configurations ran once for time and once for memory. HC, SA and GA ran with seeds 0–9; the table uses their average cost and time. Memory is a separate tracemalloc peak in KiB, excluding map creation and plotting. For local search, memory is measured at seed 0.')
data=[['Algorithm','Cost','Time (s)','Peak KiB','Optimal runs','Optimal?','Complete?']]
for r in rows:
 data.append([r['algorithm'],f"{float(r['cost']):.1f}",f"{float(r['time_s']):.5f}",f"{float(r['peak_kib']):.1f}",f"{r['optimal_hits']}/{r['trials']}",r['guaranteed_optimal'], 'Yes*' if int(r['trials'])==10 else 'Yes'])
tab(data,[75,55,70,62,70,64,64])
p('Optimal runs means cost matched UCS (223.6). Optimal? refers to a theoretical guarantee. *Local search always obtains a feasible route on this connected map through randomized DFS initialization, but is not a guaranteed optimal solver or a general disconnected-map solver.')
data=[['Search','Generated','Expanded','Max frontier']]
for r in rows[:8]:data.append([r['algorithm'],r['generated'],r['expanded'],r['frontier']])
tab(data,[105,105,105,105])
p('Graph metrics are not applicable to HC, SA or GA; GA population size is 100. The original DFS and IDS counters include the goal test, unlike the other graph methods. IDS accumulates counts over all depth limits. Full paths are saved in paths.json.')
h('5. Analysis')
p('BFS and IDS find minimum-hop routes, not necessarily the shortest distance. DFS found a much longer route (497.7) because it explores deep branches without considering cost. IDS repeated work and expanded 705,943 nodes; its small frontier did not prevent a large traced peak because the implementation stores search histories. Greedy was fast but its routes cost more than UCS. Both A* versions found the same optimum as UCS; h1 explored 1,407 nodes versus 1,973 for UCS and 1,968 for h2. A* with h1 is our recommendation because it preserves solution quality and reduces search work, although it was not the fastest in this single timing run.')
page()
h('6. Local search setup and results')
p('A solution is a complete path from start to goal with no repeated cities. Its objective is to minimize total road cost. Randomized DFS provides the first valid path. A neighbor replaces part of the route with a short random walk that joins a later city without repeating earlier cities.')
p('<b>Hill Climbing:</b> accept only cheaper paths. Restart up to 5 times; each restart allows up to 20,000 iterations and stops after 2,000 unsuccessful moves. <b>Simulated Annealing:</b> accept improvements and sometimes worse moves with probability exp(-delta/T). Start at T = 60, multiply by 0.9995 at each step, stop below 0.1 or after 50,000 iterations. Both use a maximum reroute walk of 8.')
p('<b>Genetic Algorithm:</b> population of 100 valid paths, fitness = 1/cost, tournament size 3, retain two elites, crossover at a shared city and remove loops, mutate by rerouting with probability 0.5, run 200 generations. Elitism keeps the best path.')
data=[['Method','Best','Mean','Worst','Mean time (s)','Optimal']]
for r in local:data.append([r['algorithm'],f"{float(r['best_cost']):.1f}",f"{float(r['average_cost']):.2f}",f"{float(r['worst_cost']):.1f}",f"{float(r['average_time_s']):.3f}",r['optimal_hits']+'/10'])
tab(data,[65,68,75,68,100,75])
p('All 30 routes were valid. GA was the strongest local method; it matched the optimum twice and averaged just 1.4% above UCS. HC can stay in local minima; SA can escape some minima but its cooling schedule and neighborhood can still produce costly routes. GA needs more time for repeated selection and crossover.')
h('7. Parameter justification')
data=[['Algorithm','Parameter','Value','Mean cost','Mean time (s)']]
for r in tuning:data.append([r['algorithm'],r['parameter'],r['value'],f"{float(r['mean_cost']):.1f}",f"{float(r['mean_time_s']):.3f}"])
tab(data,[75,110,65,85,115])
p('This small check uses seeds 0–2, not the full final experiment. HC patience 2,000 gave the best mean cost among tested values. SA T0 = 60 gave a slightly better mean cost than 5, but took longer; this is a trade-off, not proof of a universal best setting. The lower temperature was also competitive. The teammate GA sweep favored population 100 and mutation 0.5 with 200 generations (mean cost 226.72).')
page()
h('8. Informed search visualizations')
pic('informed_maps.png',490,570,'Figure 1. Explored cities (blue) and final paths (red), with start and goal highlighted.')
p('Both A* paths have cost 223.6, but h1 spends less time exploring irrelevant areas. Greedy explores fewer nodes in this test but may take a longer route.')
page()
h('9. Summary and convergence')
pic('summary.png',490,310,'Figure 2. Cost, time, peak memory and graph expansions (log scale where indicated).')
pic('local_search_convergence.png',490,165,'Figure 3. Local best-cost histories averaged over ten seeds; shaded areas show their minimum and maximum.')
p('The time and memory bars are measured values, not theoretical bounds. The local methods use a different meaning of an iteration than graph search, so their iterations are not plotted as expanded nodes.')
h('10. Conclusion')
p('A* with h1 is the most suitable method for our fixed, weighted city routing problem. UCS is a useful exact baseline; Greedy can trade accuracy for speed. Local search can be useful when the objective changes or a good enough route is acceptable, but did not outperform exact search here.')
page()
h('11. Optional minimax bonus: adversarial traffic')
p('City routing normally has one decision maker. To apply minimax, we added a separate two-player traffic scenario without changing the original comparison. MAX chooses one road and doubles its cost; MIN observes the change and chooses the cheapest valid route. The payoff is the minimum route cost under that traffic scenario. The adversary wants to make this cost as high as possible.')
p('The minimax implementation evaluates each road on an original shortest path. Roads outside that path need not be tested: slowing them leaves at least one original cheapest route available, so they cannot increase the minimum cost. For each candidate road, UCS computes the exact MIN response. MAX then chooses the largest of those minimum costs. The original road cost is restored after every trial.')
tab([['Measurement','Result'],['Normal cheapest distance','223.6'],['Worst road','City1363 - City1444'],['Traffic multiplier','2'],['Worst-case best response','228.2'],['Road scenarios tested','98']],[200,245])
p('This is a two-ply minimax game with perfect information, not a claim that minimax is necessary for ordinary routing. The road costs used for the main benchmark are unchanged. The bonus is run with python bonus.py. Its eligibility is subject to the instructor’s interpretation of the bonus.')
h('12. Contribution and sources')
p('Shehab Osama Magdy (202402196): integration, all-method comparison, memory measurement, result validation, summary charts, README, report and video-script assembly, and the minimax extension. Members 1–3 supplied the heuristic search, local-search helpers/HC/SA, and GA/experiments respectively. The separate contribution statement must be completed with their names and IDs and confirmed by the team.')
p('<b>Sources:</b> CSAI 301 Project Description (provided course brief); Phase 2 Task Split: City Map Routing (team planning document, Dec 17, 2026); team City-Map-Search source archive and measured CSV results. OpenAI ChatGPT assisted with integration, analysis, test design, report wording and the bonus; the team should review and understand all submitted code.')
p('Tests: graph routes, matching A*/UCS costs, minimax against a small diamond map, and the teammate’s 10 GA/runner tests passed. The timing results were recorded in Python 3.12.16 and may differ on another computer.')
def footer(c,d):
 c.setFont('Times-Roman',9); c.drawString(49,29,'CSAI 301 | City Map Routing');c.drawRightString(A4[0]-49,29,str(d.page))
SimpleDocTemplate(str(root/'report/Phase_II_Report.pdf'),pagesize=A4,leftMargin=48,rightMargin=48,topMargin=42,bottomMargin=42).build(story,onFirstPage=footer,onLaterPages=footer)
