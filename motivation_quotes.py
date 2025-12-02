import random


# Motivational quotes
motivational_quotes_list=["The weights ain't gonna lift themselves!", 
                          "Nosta nosta vittu!", 
                          "Cmoon push push!", 
                          "Stop playing and take the bigger weights!",
                          "Suutu jo!",
                          "I'm not gonna give the reps for free!",
                          "No pain no gain!",
                          "No excuses!",
                          "Lord, Give me one more!",
                          "The pain you feel today will be the strength you feel tomorrow!",
                          "You don't have to be extreme, just consistent!",
                          "What hurts today makes you stronger tomorrow!",
                          "Who dares wins!",
                          "If you have lost everything, remember there is still honour!",
                          "Learn to suffer without complaining!",
                          "No matter how tall the mountain is, it cannot block the sun!",
                          "Failure is not falling down but refusing to get up!",
                          "Embrace the struggle, for it shapes the warrior within!",
                          "The brave may not live forever, but the cautious do not live at all!",
                          "If you are going through hell, keep going!",
                          "You are in danger of living a life so comfortable and soft that you will die without ever realising your true potential!",
                          "Who's gonna carry the logs!",
                          "Who's gonna carry the boat!"
                        ]


def get_random_quote():
    return random.choice(motivational_quotes_list)

