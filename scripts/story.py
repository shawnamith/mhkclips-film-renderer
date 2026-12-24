"""Original offline MHKCLIPS story template and storyboard generator."""
import json
import pathlib
import re

CHAPTERS = [
 ("The Impossible Morning", [
 ("City After Dark","Ethan crosses a rain-soaked city on his way home. Everything looks ordinary, but an uneasy feeling follows him."),
 ("A Strange Notification","His phone lights up with a message that cannot be dismissed. It says that time itself is breaking."),
 ("The First Distortion","Streetlights blink out in sequence. Raindrops stop in the air, and the city becomes terrifyingly silent."),
 ("The World Freezes","Cars and pedestrians remain perfectly still. Ethan moves through the frozen street, searching for someone who can hear him."),
 ("The Flash","A ring of white light opens beneath his feet. He reaches for a railing, but the street vanishes."),
 ("The Fall","He tumbles through darkness filled with distant voices and fractured memories of his own life."),
 ("An Unknown Field","Ethan wakes in wet grass under a pale sky. There are no buildings, roads, or power lines anywhere."),
 ("The Village","Beyond a hill he sees thatched rooftops and smoke rising from fires. This is not the city he remembers.")
 ]),
 ("A World Without Technology", [
 ("The Empty Road","Ethan follows a muddy track and checks his phone. There is no signal, no map, and no explanation."),
 ("A Thousand Years Earlier","A wooden cart passes him, pulled by a tired horse. The driver stares at Ethan's strange clothes."),
 ("Market Day","At the village market, people trade bread, wool, and iron tools. Ethan realizes he has no usable money."),
 ("The Last Battery","His phone still holds a little power. He turns the screen off, suddenly afraid of losing his final connection home."),
 ("The Stranger","Villagers gather around him, whispering. His shoes and bright fabric seem impossible to them."),
 ("Elara Appears","A young healer named Elara approaches carefully. She offers water instead of asking threatening questions."),
 ("The Guards","Two armed watchmen push through the crowd. Ethan cannot explain where he came from or why he is there."),
 ("A Small Mercy","Elara persuades the guards to let him stay until morning. Ethan follows her, uncertain whether to trust anyone.")
 ]),
 ("The First Night", [
 ("The Shelter","Elara leads Ethan to a rough timber hut. Smoke curls through the rafters, and cold wind enters through the walls."),
 ("No Electricity","He reaches for a light switch that does not exist. A tiny flame is the only protection against the dark."),
 ("The Phone Screen","Ethan studies his battery icon, knowing that every second of light might be his last."),
 ("Faces From Home","He opens a photograph of his family. For a moment, the distance between centuries feels unbearable."),
 ("Outside the Walls","The forest beyond the hut rustles with animals. Nothing outside is familiar, and no help is coming."),
 ("The Wolves","A distant howl breaks the silence. Ethan realizes that surviving here means learning rules he has never needed."),
 ("The Dying Fire","The last embers fade. He pulls his hoodie close and watches Elara add another piece of wood."),
 ("A Decision","Before sunrise, Ethan decides to stop waiting for rescue. If he is trapped here, he must become useful.")
 ]),
 ("Learning to Survive", [
 ("Carrying Water","Ethan begins by hauling water from a stream. The work is exhausting, and every bucket teaches him humility."),
 ("The Fields","He helps farmers repair a fence. His soft hands blister while the villagers watch his determination."),
 ("The Blacksmith","Aldric, the village blacksmith, shows him a heavy beam that no one can lift into place."),
 ("A Simple Idea","Ethan sketches a pulley in the dirt. It is not magic, just a forgotten piece of ordinary knowledge."),
 ("Building Together","They cut wood and thread rope through a crude wheel. Aldric tests every joint before trusting the design."),
 ("The First Lift","The beam rises slowly above the ground. For the first time, the villagers look at Ethan with wonder."),
 ("A New Friend","Elara laughs when Ethan celebrates too soon and falls into the mud. Their friendship grows without shared words."),
 ("The Shared Meal","That night the village offers him bread beside the fire. He is still a stranger, but no longer alone.")
 ]),
 ("Winter Is Coming", [
 ("Cold Wind","Weeks pass, and the fields turn silver with frost. Ethan learns that winter is more dangerous than any guard."),
 ("Empty Stores","A poor harvest leaves the village short of grain. Families begin counting every handful of food."),
 ("Finn Falls Ill","A young boy named Finn collapses near the well. His breathing is shallow, and his mother calls for Elara."),
 ("A Worried Family","Ethan kneels beside Finn, frightened by how little he can do without modern medical supplies."),
 ("Clean Water","He helps boil water and keep the boy warm. He knows these simple measures cannot solve every illness."),
 ("The Long Watch","Elara stays awake through the night. Ethan keeps the fire alive and listens for each fragile breath."),
 ("No Easy Cure","By morning Finn is still weak. Ethan realizes that knowledge from the future does not make him a doctor."),
 ("A Fragile Hope","Finn finally opens his eyes and reaches for his mother's hand. The room fills with quiet relief.")
 ]),
 ("The Fire", [
 ("Smoke at Dusk","A spark catches the dry roof of the grain store. Smoke climbs into the darkening sky."),
 ("The Alarm","The village bell rings wildly. People run toward the well as flames spread between the buildings."),
 ("A Child Missing","Someone shouts that Finn is still inside the store. Ethan sees movement behind a burning doorway."),
 ("Into the Flames","He wraps wet cloth around his face and rushes toward the entrance before anyone can stop him."),
 ("The Fallen Beam","A beam crashes down, blocking the way out. Ethan searches through smoke for another opening."),
 ("The Rescue","He finds Finn beneath a table and pulls him toward a gap in the wall."),
 ("The Collapse","They escape as the roof gives way. Ethan falls to the ground, coughing, while villagers carry Finn to safety."),
 ("What Was Lost","The grain store is destroyed. Ethan understands that saving one life has not ended the village's struggle.")
 ]),
 ("The Last Signal", [
 ("The Phone Awakens","That night, Ethan's phone vibrates inside his pocket. Its dead screen suddenly glows with an unfamiliar symbol."),
 ("One Percent","A countdown appears beside the battery icon. Whatever brought him here may be opening a path home."),
 ("The Hill","He runs toward the same hill where he first arrived. Elara follows, calling his name through the wind."),
 ("The Portal","A circle of white light opens over the grass. Inside it, Ethan can see the street he left behind."),
 ("The Choice","He looks back at the village and the people who kept him alive. Returning home means leaving them forever."),
 ("Goodbye","Elara places a small carved wooden token in his hand. Neither of them knows how to say a proper goodbye.")
 ]),
 ("The Life He Changed", [
 ("Final Seconds","The portal begins to close. Ethan grips the token and makes his choice before the last light disappears."),
 ("Through Time","He steps into the brightness, carrying the memory of smoke, winter, and the people who trusted him."),
 ("Back in the City","The sound of traffic returns. Ethan stands on the same street, surrounded by people who never noticed his absence."),
 ("The Photograph","At home, he searches the history of the village and finds a photograph of a weathered memorial stone."),
 ("A Name in Stone","The inscription honors a stranger who helped the village survive. Ethan sees his own name beneath the faded letters."),
 ("What Remains","He sets Elara's wooden token beside his phone. The past is gone, but what he did there still matters.")
 ])
]

def build(topic, count=60):
    topic = topic.strip()
    if not topic or len(topic) > 160:
        raise ValueError("Topic must contain 1–160 characters")
    shots = []
    for chapter, entries in CHAPTERS:
        for title, narration in entries:
            shots.append({"index":len(shots)+1,"chapter":chapter,"title":title,
                          "narration":narration,"duration":8,
                          "visual_prompt":f"Original cinematic illustrated motion graphic: {title}. {narration} Consistent Ethan navy hoodie, period-appropriate village, no text embedded in scenery."})
    if count not in (3,60):
        raise ValueError("Count must be 3 or 60")
    return {"topic":topic,"story_title":topic,"mode":"original_offline_template",
            "limitations":"This is a fixed original time-travel story template, not a generative AI writer; adapt for other topics manually.",
            "shots":shots[:count]}

def main():
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument("--topic",default="What If You Were Trapped 1,000 Years in the Past?")
    parser.add_argument("--preview",action="store_true")
    args=parser.parse_args()
    pathlib.Path("output").mkdir(exist_ok=True)
    data=build(args.topic,3 if args.preview else 60)
    pathlib.Path("output/storyboard.json").write_text(json.dumps(data,indent=2))
    pathlib.Path("output/script.txt").write_text("\n\n".join(s["narration"] for s in data["shots"]))
    pathlib.Path("output/shot_prompts.txt").write_text("\n\n".join(f'{s["index"]:03d}: {s["visual_prompt"]}' for s in data["shots"]))
    print(f'Prepared {len(data["shots"])} scenes for {args.topic}')

if __name__=="__main__":
    main()
