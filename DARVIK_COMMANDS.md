# Darvik Voice Commands

Say \`Hindi mode\` to use Hindi speech recognition or \`English mode\` for
Indian English. Try \`दूसरा फोल्डर सेलेक्ट करो\` or \`पहला फोल्डर खोलो\`
with File Explorer in front. "This folder" means the focused Explorer item.
During a reply the offline stop listener interrupts speech without sleeping.
Say \`Stop listening\` while listening to enter sleep mode.

## Multiple monitors and file transfers
Displays are numbered from left to right. Say `List screens`,
`Move this window to screen two`, or `Scroll down on screen three`.
Enable the ring beside Pause for `Read all screens` or
`Click settings on screen two`. Check the pointer before saying `Confirm click`.

Say `Select file invoice`, then open a destination folder through Darvik.
Say `Copy selected file here` or `Move selected file to downloads`.
Check the spoken name and destination and say `Confirm copy`,
`Confirm move`, or `Cancel`. Existing files are never replaced.

## Interruptions and local windows
Say `Stop` or `Stop speaking` to sleep. Say `Darvik wake up` to resume.
The pause button disables both listeners until you resume manually.
Use `List windows`, `What window am I in` or `Switch to Notepad`
for local window controls. Screen descriptions require the ring button.

## Screen assistance
Click the ring beside Pause, approve Groq screen sharing, then focus the
window you want to use.

- `What is on my screen`
- `Screen assist explain this error`
- `Screen assist find the settings button`
- `Screen assist scroll down to the pricing section`

Only confirm a pointer position you have checked. Say `Confirm click`
or `Cancel`. Avoid sensitive windows. Each task sends up to four active
window images to Groq, regardless of the chat model selection. Use the ring
again to turn sharing off. No images are saved locally by Darvik.

## Adobe designs
- `Create a geometric sunset poster titled Sunset in Illustrator`
- `Make a square blue and gold music flyer in Photoshop`
- `Ask NVIDIA to create a poster in Illustrator` (say `Ask NVIDIA create a poster in Illustrator`)

Each design starts a new unsaved document. Save it from Adobe.
The model menu controls Ask AI and designs. Auto tries Groq first.
Usage shows successful calls since launch and quota snapshots when reported.
Whisper uses Groq independently of this menu.

## Groq voice assistant
Run `Setup Groq.bat` and paste your Groq key into the hidden prompt.
Choose Y to send awake voice clips to Groq Whisper. Google remains the
fallback and handles wake detection. Choose N to keep Google recognition.
Keys are stored in the Windows user environment, accessible to your programs.
Restart Darvik. Say `Ask AI` for Groq with NVIDIA fallback on rate limits
or service outages if configured. Say `Ask Groq` or `Ask NVIDIA` to pin one.

## Optional NVIDIA backup
Run `Setup NVIDIA.bat` once. Generate a key on NVIDIA's model page and paste
it into the hidden prompt. After a successful test it is stored in your
Windows user environment, readable by programs running as you.
Restart Darvik.
Each request is independent. Avoid dictating secrets.

- `Ask AI how can I organize my project files`
- `Ask AI take me to the D drive`
- `Ask AI find piano lessons on YouTube`
- `Ask AI bring up the audio settings`

## Conversation
- `Darvik how are you`
- `Darvik good morning`
- `Darvik I am sad`
- `Darvik give me suggestion`
- `Darvik what can you do`
- `What is the time`
- `What is the timing`

## Web
- `Open youtube`
- `Open google`
- `Open whatsapp`
- `Open whatsapp web`
- `Open whatsapp application`
- `Open teams`
- `Open website example.com`
- `Search google for python tutorial`
- `Search youtube for music`
- `Search on youtube for music`
- `Youtube search for music`
- `Open Jio Hotstar`
- `Search this website for cricket`
- `Search Hotstar for Avengers`
- `Play result Avengers`
- `Play this video`
- `Read page options`
- `Show site functions`
- `Read website functions`
- `Open link pricing`
- `Open button sign in`
- `Click login`
- `Open number 3`
- `Click second result`
- `Choose first option`
- `Type rutvik@example.com in email`
- `Fill search with cricket`
- `Go back`
- `Go forward`
- `Refresh page`
- `Full screen`
- `Open first video`
- `Open second video`
- `Open video by title`
- `Open channel code with harry`
- `Make video fullscreen`
- `Skip forward`
- `Skip back`
- `Zoom in`
- `Zoom out`
- `Set zoom 85 percent`
- `Scroll down`
- `Scroll up`
- `What is artificial intelligence`
- `Who is Sundar Pichai`
- `Tell me about Python`

## Learning
- `Learn about artificial intelligence`
- `Remember about machine learning`
- `What did you learn about artificial intelligence`

## Chat Control
- `Open whatsapp`
- `Open whatsapp web`
- `Open whatsapp application`
- `Open teams`
- `Open chat with Rutvik`
- `Open whatsapp chat Rutvik`
- `Open teams chat Rutvik`
- `Message Rutvik saying I will call you later`
- `Send message to Rutvik saying I am on the way`
- `Send whatsapp message to Rutvik saying please check this`
- `Send teams message to Rutvik saying meeting is ready`
- `Attach file resume`
- `Attach photo latest`
- `Attach latest photo`
- `Send photo latest to Rutvik`
- `Send latest photo to Rutvik`
- `Send file invoice to Rutvik`
- `Select photo beach`
- `Select file invoice`
- `Attach selected photo to Dev Patel`
- `Send selected photo to Dev Patel`
- `Send selected file to Dev Patel`
- `Send message`

## Music
- `Play music`
- `Play believer song`
- `Play Kesariya`
- `Play Shape of You video`

## Apps
- `Open notepad`
- `Open calculator`
- `Open visual studio`
- `Open vs code`
- `Open chrome`
- `Open settings`
- `Open sound settings`
- `Open this PC`
- `Show available drives`
- `Open C drive`
- `Open D drive`
- `Open E drive`
- `Open F drive`
- `List folders`
- `Folders in D drive`
- `List files`
- `Files in F drive`
- `Open folder movies`
- `Open folder photos in F drive`
- `Select file invoice`
- `Select file invoice in D drive`
- `Select photo birthday`
- `Open file 747`
- `Select 747`
- `VID`
- `First`
- `Second`
- `Third`
- `Close notepad`
- `Close chrome`
- `Open any installed Start menu app by name`

## Desktop Control
- `Take screenshot`
- `Show desktop`
- `Minimize window`
- `Maximize window`
- `Restore window`
- `Close window`
- `Switch window`
- `Open task manager`
- `Lock computer`
- `Type hello world`
- `Press enter`
- `Copy`
- `Paste`
- `Select all`
- `Save`
- `Undo`
- `New tab`
- `Close tab`
- `Close three tabs`
- `Next tab`
- `Previous tab`
- `Scroll down`
- `Scroll up`
- `Set volume 58 percent`
- `Write message I will call you later`
- `Send message`

## System
- `Volume up`
- `Volume down`
- `Mute`
- `Sleep my computer`
- `Restart my computer`
- `Shutdown my computer`

## Wake And Pause
- `Stop working`
- `Darvik wake up`

## Next Big Upgrade
For Gemini-level conversation, connect Darvik to an AI model API. Then it can answer open-ended questions, understand emotion better, summarize pages, plan tasks, and operate apps more intelligently.
