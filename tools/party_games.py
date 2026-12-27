"""Mr and Mrs questions and hen party games: copy for the two free pages.

The paid kit's own content is never kept here, because this repository is public.
"""

# The paid kit. Leave url empty until the Payhip product is live: the pages then show no buy box.
KIT = {"name": "Mr and Mrs and Hen Party Games Kit", "price": "£7", "url": "https://payhip.com/b/S4YGn"}

# ---------- /mr-and-mrs-questions ----------
# Written about "your partner", so they suit any couple.

QUESTIONS = [
    ("How you met", [
        "Where did you first meet?",
        "What was your partner wearing on your first date?",
        "Who made the first move?",
        "What did you eat or drink on your first date?",
        "Who said \"I love you\" first?",
        "What was your partner's first impression of you?",
        "Where was your first kiss?",
        "Who was the first friend or relative your partner told about you?",
        "What was the first film or series you watched together?",
        "Where did you go on your first trip away together?",
        "How long were you together before you met each other's parents?",
        "What nearly went wrong with the proposal?",
    ]),
    ("Everyday life", [
        "Who takes longer to get ready?",
        "Who is the better driver?",
        "Which side of the bed does your partner sleep on?",
        "Who is more likely to load the dishwasher badly?",
        "What is your partner's usual takeaway order?",
        "Who hogs the duvet?",
        "Which household job does your partner pretend not to notice?",
        "How does your partner take their tea or coffee?",
        "Who controls the TV remote?",
        "What time does your partner's alarm go off, and how many times do they snooze it?",
        "What does your partner always forget when they leave the house?",
        "Who spends more on a weekly shop?",
    ]),
    ("Likes and dislikes", [
        "What is your partner's favourite film?",
        "Which food will your partner not touch?",
        "What would your partner order as a last meal?",
        "Which song always gets your partner dancing?",
        "What is your partner's biggest pet hate?",
        "Which celebrity does your partner have a crush on?",
        "What is your partner's drink of choice at the bar?",
        "Which of your outfits does your partner like best?",
        "Which TV programme does your partner watch without you?",
        "What is your partner's favourite place in the UK?",
        "Which of your habits drives your partner up the wall?",
        "What present from you did your partner secretly not like?",
    ]),
    ("Funny", [
        "What is the most embarrassing thing your partner has done in front of your family?",
        "What is your partner's worst dance move?",
        "Which nickname would your partner hate everyone here to know?",
        "What is the worst haircut your partner has ever had?",
        "What is the silliest thing you have ever argued about?",
        "Which animal is your partner most like first thing in the morning?",
        "What would your partner be arrested for?",
        "What is the worst meal your partner has ever cooked?",
        "If your partner were a biscuit, which one would they be?",
        "What does your partner do when they think nobody is watching?",
        "Which song does your partner sing with the wrong words?",
        "What is the oldest thing in your partner's wardrobe?",
    ]),
    ("Sweet", [
        "What did your partner notice about you first?",
        "When did your partner know you were the one?",
        "What is your partner's favourite memory of the two of you?",
        "What does your partner love most about you?",
        "What is the kindest thing you have done for your partner?",
        "What small thing do you do that always makes your partner smile?",
        "Which of your qualities would your partner like to have?",
        "Where does your partner see the two of you in ten years?",
        "What are they most looking forward to about being married?",
        "Which day would your partner live again if they could?",
        "What song makes your partner think of you?",
        "What is the best present you have ever given your partner?",
    ]),
    ("Cheeky", [
        "Who is the better kisser?",
        "Which of you falls asleep first on a big night in?",
        "What is your partner's favourite part of your body?",
        "What is your partner's best chat-up line?",
        "Where is the strangest place you two have kissed?",
        "Which of you is more likely to flirt their way out of a parking ticket?",
        "What does your partner wear in bed?",
        "Who is more likely to start something when you are already running late?",
        "What outfit would your partner pick for you?",
        "Which of you is the bigger flirt after two drinks?",
        "What does your partner do when they are trying to get your attention?",
        "Which fictional character would your partner run away with?",
    ]),
]

MM_FAQ = [
    ("How do you play Mr and Mrs at a hen party?",
     "Before the party, ask the partner 10 to 20 questions and write down or film the answers. At the party, ask the bride what she thinks her partner said. She scores a point each time she gets it right. Read out or play the partner's answer after each one."),
    ("How many questions do you need for Mr and Mrs?",
     "Twenty is plenty for most parties. Allow a minute or so for each question, or longer if you are playing back video answers."),
    ("What happens when the bride gets one wrong?",
     "That is up to you. A small forfeit works well: a sip of her drink, a silly prop to wear, or a dare chosen by the group. Agree it with her first so nobody is put on the spot."),
    ("Can both partners play at the same time?",
     "Yes, and it suits an engagement or joint party. Sit the couple back to back and give each of them one of their own shoes and one of their partner's. Ask \"who\" questions and they hold up the shoe of the person they think fits. That version is often called the shoe game."),
    ("Do the questions work for any couple?",
     "Yes. Every question here says \"your partner\", so they work whoever is getting married. Change the name of the game to suit."),
]

# ---------- /hen-party-games ----------
# name, players (min, max), minutes, places, mood, needs, how to play

GAMES = [
    ("Mr and Mrs", 4, 40, 25, ("home", "out"), "classic", "Questions and the partner's answers",
     "Ask the partner a set of questions before the party. On the day, the bride guesses what they said and gets a point for every match."),
    ("Who knows the bride best?", 5, 30, 15, ("home", "out"), "calm", "Paper and pens",
     "The bride answers ten questions about herself in secret. Everyone else writes down what they think she said. Most matches wins."),
    ("Toilet roll wedding dress", 6, 30, 25, ("home",), "silly", "Two or three toilet rolls per team",
     "Split into teams of three or four. Each team picks a model and has ten minutes to make a wedding dress from toilet roll. The bride picks the winner."),
    ("Hen party bingo", 4, 30, 60, ("home", "out"), "easy", "Bingo cards and pens",
     "Fill each card with things likely to happen, such as \"someone cries\" or \"the bride mentions the seating plan\". Tick them off through the day. First to a line wins, then a full card."),
    ("Two truths and a lie", 4, 15, 20, ("home", "out"), "calm", "Nothing",
     "Each guest tells two true stories about the bride and one made-up one. The group votes on the lie. Good when guests don't all know each other."),
    ("Whose memory is it?", 5, 25, 20, ("home", "out"), "calm", "Slips of paper and a bowl",
     "Everyone writes a favourite memory of the bride without signing it. She draws them one at a time and guesses who wrote each one."),
    ("Never have I ever", 4, 20, 20, ("home", "out"), "cheeky", "Drinks, sweets or counters",
     "Take turns to say something you have never done. Anyone who has done it takes a sip or gives up a sweet. Last player with sweets left wins."),
    ("Dare cards", 4, 20, 45, ("home", "out"), "cheeky", "Dare cards",
     "Shuffle a stack of small dares and let people draw one through the night. Keep them kind, and let anyone swap a card they don't fancy."),
    ("Wedding charades", 6, 20, 25, ("home",), "silly", "Slips of paper and a timer",
     "Write down wedding moments, songs and films. Teams take turns to act them out, with one minute a turn and no talking."),
    ("Pass the parcel with forfeits", 5, 20, 20, ("home",), "silly", "A wrapped present and music",
     "Put a question or small forfeit between each layer of paper. Whoever is holding the parcel when the music stops takes a layer off and does it."),
    ("Bridal quiz", 4, 40, 25, ("home", "out"), "classic", "Quiz questions and answer sheets",
     "Mix general knowledge about weddings with rounds about the couple. Play in teams of three to five so nobody is stuck on their own."),
    ("The anniversary match", 4, 30, 10, ("home", "out"), "calm", "The anniversary list",
     "Call out a wedding anniversary and see who can name its traditional material. Paper, cotton and leather are easy. Tin, crystal and china catch people out."),
    ("Advice for the couple", 3, 40, 10, ("home", "out"), "calm", "Cards and pens",
     "Everyone writes one piece of advice, useful or not. Read them aloud, then give the stack to the couple to keep."),
    ("Photo scavenger hunt", 6, 30, 60, ("out",), "easy", "A list and a phone per team",
     "Give each team the same list of photos to take around town, such as a statue, a red front door or the whole team mid-jump. First team back with all of them wins."),
    ("Cocktail guessing game", 4, 12, 30, ("home",), "easy", "Four or five drinks and small cups",
     "Mix a few drinks, with or without alcohol, and number the cups. Everyone writes down what they think is in each one. Check for allergies first."),
]

# Free dares and bride questions on /hen-party-games. None of these are in the paid kit.
FREE_DARES = [
    "Propose to the person opposite you using only what is on the table.",
    "Do a catwalk with whatever you can find as a train.",
    "Read out the last message you sent, if you're happy to.",
    "Make a toast in the style of a football commentator.",
    "Let someone else style your hair for the next half hour.",
    "Explain how to boil an egg as if it were a love story.",
    "Do ten seconds of your best first dance, alone.",
    "Give everyone in the group a new job at the wedding.",
    "Say the alphabet backwards, or as far as you can get.",
    "Swap seats with someone you haven't spoken to yet.",
    "Act out your worst date without speaking.",
    "Sell the bride to the group in one sentence, as if she were a house.",
]

BRIDE_QUIZ = [
    "What is the bride's middle name?",
    "Where was she born?",
    "What was her first job?",
    "Which subject did she hate at school?",
    "What was the first concert she went to?",
    "What does she order at the chip shop?",
    "What is she most afraid of?",
    "Which TV character is she most like?",
    "What is her worst habit?",
    "Where did she go on her first holiday without her parents?",
    "What is her party trick?",
    "How did the couple meet?",
]

HEN_FAQ = [
    ("How many games should you plan for a hen party?",
     "Two or three is usually enough. Pick one quick game to start while people arrive, one main game such as Mr and Mrs, and keep one spare."),
    ("What games work when guests don't know each other?",
     "Two truths and a lie and Whose memory is it? both work well, because the stories about the bride give people something to talk about. Put people who haven't met on the same team."),
    ("What are good hen party games without drinking?",
     "All of these can be played without alcohol. Swap sips for sweets in Never have I ever, and use soft drinks in the cocktail guessing game."),
    ("What games can you play in a restaurant?",
     "Mr and Mrs, bingo and the bridal quiz need only paper and pens, so they fit around a table. Tell the restaurant when you book and keep the noise in mind."),
    ("Who organises the games at a hen party?",
     "Usually the maid of honour or a bridesmaid, but anyone can. Check with the bride beforehand if there is anything she would rather not do."),
]

# ---------- /hen-party-bingo ----------
# Different prompts from the paid kit's cards.

BINGO_WORDS = [
    "Someone asks what time dinner is", "Two people wearing the same shoes", "A photo gets retaken", "The bride hugs someone", "Someone says \"to the bride!\"",
    "A lipstick is borrowed", "Someone mentions an ex", "Someone orders chips", "A phone runs out of battery", "The groom is mentioned",
    "Someone starts a conga", "A story gets exaggerated", "Someone says \"I shouldn't, but...\"", "A song everyone knows comes on", "Somebody gets the giggles",
    "Someone is wearing a plaster", "A glass is knocked", "The bride checks her phone", "Someone says \"just one more\"", "A bag goes missing for a minute",
    "Someone talks about their own wedding", "A stranger says congratulations", "Someone practises a speech", "The mother of the bride is mentioned", "A terrible photo gets deleted",
    "Someone takes a selfie in the loo", "The word \"budget\" is said", "Someone changes their shoes", "Somebody asks for the wifi code", "A pet photo is shown",
]

BINGO_FAQ = [
    ("How do you play hen party bingo?",
     "Give everyone a card and a pen at the start. When something on your card happens, tick it off. The first person to tick a full line across wins the first prize, and the first full card wins the big one."),
    ("How many bingo cards do you need?",
     "One for each guest. Every card this page makes is shuffled, so two people are very unlikely to get the same one."),
    ("Can you change the squares?",
     "Yes. Edit the list, one idea on each line, then make new cards. Things that are true to your group, such as a friend's catchphrase, get the biggest laughs."),
    ("Does anything I type get saved?",
     "No. The cards are made in your browser. Nothing you type is sent to us, and it disappears when you close the page."),
]
