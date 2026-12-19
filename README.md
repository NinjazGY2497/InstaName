# NOTICE!
This is just half of our project (the desktop app). The other half (the website) is at: https://github.com/AviS823/HackPHHS2026Winter

## Inspiration
One of our team members was frustrated when he couldn’t locate a specific file by name. Why? He ran into an issue you probably find relatable: saving tons of downloads and screenshots only to end up with a folder full of gibberish file names. “Screenshot_20261218-204612_Chrome.png”, “f47ac10b-58cc-4372-a567-0e02b2c3d479.png”. These file names are ineffective. Thus, we created InstaName, to instantly rename files to something useful when downloaded/screenshotted, or when you already have a bunch of files you want to appropriately mass-rename.
## What it does
We made two closely-related products that work together, though they can absolutely be used independently. 
### 1. The Desktop App (the main focus)
When you download an image, a Python program running in the background (barely takes up any CPU/RAM since it solves a "*small problem*") will within a few seconds __rename that file to a useful, descriptive name__. On the other hand, when screenshotting, the program realizes a new image was added to the screenshot folder and __renames it too,__ based on its content. For example, if you just took a screenshot of an Amazon logo, the app would autonomously rename the file to "amazon_logo_letter_A".

### 2. The Website
If you already have a ton of gibberish-named files laying around, such as in our teammate's downloads folder, you can __mass-drop that into our website__. Then you can __mass-download all those renamed files__.

### 3. Technical Explanation (How it Works)
For the Python Desktop program, it detects a new image added to a folder (such as the Downloads or Screenshots folder) by using a library called `watchdog`. Then it sends it to a multimodal LLM hosted on Groq using an API key, asking it to analyze the contents of the image and create the filename. Finally, it sends back the accurate filename and the file gets renamed.

## How we built it
We utilized an assortment of programming languages consisting of HTML, JS, CSS, JSON, and Python. 
## Challenges we ran into
We were struggling to implement the API key, and the compression of images in order to preserve efficiency while still giving the user a commendable experience. 
## Accomplishments that we're proud of
We proud of being able to compress and descale images to reduce token usage, and prompt an AI to take in input given by the user and give the output of a fully renamed file. We were also able to map images to JSON.
## What we learned
We learned that we can utilize the compression algorithms to save and scale down resolution to reduce the sides so that our program remains efficient and accurate.
# Whats next 
The implementation of better compression algorithms, and the ability to account for more file types, the utilization of local models rather than an API key for reliability and privacy. Also a feature to be able to leave the website while it's processing and come back when it's done. 
