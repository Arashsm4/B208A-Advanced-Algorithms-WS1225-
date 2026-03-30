# B208A-Advanced-Algorithms-WS1225
B208A Advanced Algorithms (WS1225)

Well, I believe this project and the whole system are actually useful. last week as I was running to catch bus to come to berlin from work some car did not look at the passage and the mirror hit me I fell (thankfully I'm okay I think) then I missed it. I had two options: first, I could wait for another bus, which would have come one hour late; second, I could take the two-hour-late train; or third, I could run to the city and get the train. I calculated the path I had to run to the city, then I had six different paths to reach the train, so I had to do the entire process in my mind. To be honest, I did the poor version, and I wish I had studied more, but somehow I managed to make the nodes and lines and give them weight by the amount of time, their curve, and distance. Cut to the short, I managed to reach there not only on time but earlier, and also got a doner to eat, and then ran to my innovation presentation for Prof Tillman(later on, the train got delayed in between, so I reached 5 minutes late to the presentation). end of story, apparently it's wrong that people say these are not useful. Thanks to it, I get to eat doner, and also Google Maps was saying that I would reach 14:34. I reached 12:24, so 10 minutes is quite a big difference. But maybe I'm mistaking it, and it's a completely different story.

THE BERLIN TRANSIT PATHFINDING MODEL
The U-Bahn is a maze and the S-Bahn is a mystery but this project makes sense of the madness. We have mapped a high-traffic slice of Berlin into a weighted graph to find the fastest way across the city without the need for a degree in urban planning.

THE NODES
The system tracks six primary locations: Theodor-Heuss-Platz (Home), GISMA Berlin (University), Charite Mitte (Hospital), Siemens Berlin (Work), Nollendorfplatz (The Local Bar), and Tempelhof (The Park). These represent the essential pillars of a daily Berlin commute.

THE ALGORITHMS
This project implements Dijkstra’s Algorithm as the primary engine for calculating the shortest path based on travel time in minutes. It also includes an A* Search implementation for comparison using straight-line heuristics to see if we can beat the baseline efficiency.

TECHNICAL DETAILS
The network is stored as an Adjacency List to keep memory usage low and performance high. The graph is sparse because even in Berlin you cannot teleport directly from the west end to the south without hitting a few stops in between. Each edge weight represents a realistic estimate of travel time between stations.

HOW TO RUN
The implementation is a self-contained Python model. It uses a Graph class to manage nodes and edges with built-in error handling for non-existent paths. Simply define your start and end points and let the algorithms battle it out for the fastest route.

SCENARIOS TESTED
The model has been verified against five real-world travel patterns including the 22-minute emergency dash from home to the hospital and the 12-minute social hop from university to the park. It works because it is simple and it stays simple.
