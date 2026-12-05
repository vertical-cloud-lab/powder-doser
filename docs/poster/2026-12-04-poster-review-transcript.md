# Three-auger doser poster review, 2026-12-04 (redacted)

Sterling Baird and the student presenting the three-auger ("tri-star") doser poster for HIYER
([issue 225](https://github.com/vertical-cloud-lab/powder-doser/issues/225),
[PR 227](https://github.com/vertical-cloud-lab/powder-doser/pull/227)), going through the student's first draft on
2026-12-04 from 2:08 PM Mountain time (21:08 UTC). The recording runs 1 h 14 min. They cover the main message, the
audience and the chemistry behind the design, the layout, the author list, and the Claude sessions started on PR 227
during the meeting. At the end they turn to the tri-auger design review
([issue 228](https://github.com/vertical-cloud-lab/powder-doser/issues/228)) and a review of the single-auger
manuscript. It was transcribed with Whisper `large-v3-turbo` and checked against Google Recorder's own transcript,
seven weak stretches were re-run with Whisper `large-v3`, and then it was cleaned by hand. Speakers are labeled by
reading, because Recorder's speaker labels were unreliable.

**This is redacted for a public repo.** The student is labeled "Student", and three other lab members are labeled by
letter: **A** (whose single-auger doser this design builds on, and who is building a large carousel doser), **B**
(who has printed parts for the doser) and **C** (no longer on the project; did much of the electronics and PCB
work). A HIYER program contact is not named. Left out: a stretch about grading, the student's schedule outside this
project, remarks about how people have been doing, and the goodbyes. Each cut is marked `[...]`. Don't guess at what
was cut, in commits or in comments. Words in square brackets were added for sense, or are a best guess at a misheard
word; `[unclear]` marks speech neither transcript got. Italic lines describe what was happening (a video playing,
typing, screen navigation).

## Points for the poster (PR 227)

Times are in the recording. Several of these became comments on PR 227 while the meeting was going on, in Sterling's
comments of 21:54, 22:07 and 22:10 UTC.

- **Write a message, not a description.** The draft's title ("Programmable Multi-Auger Powder Dispenser for
  Self-Driving Labs") describes the work. The headline should be one full sentence that someone walking by remembers
  ([14:21], [17:21]). Candidates said in the meeting:
  - the student's: "Our generatively prototyped three-auger powder dispenser could be the answer to chemists'
    prayers", or "...could be the latest and greatest in chemistry labs" ([32:01]). Sterling: "I like that kind of
    thing, because I think there's some colloquial way of describing it" ([32:30]), and "the answer to a chemist's
    prayer: that idea that this is really helping chemists in a significant way" ([46:32]);
  - Sterling's start on one: "We generatively prototyped a versatile powder dispens[er]..." ([19:59]);
  - for comparison, the single-auger poster's message, "AI agents helped us design the best powder dispenser
    (maybe), but engineers still have job security" (as Sterling quoted it on PR 227), has a hook ([17:33]-[17:54]).
- **Lean on the chemistry.** This design exists because of the collaboration with Phil Lampkin's group at the
  University of Utah ([16:07]). The lab's other multi-doser work (a large carousel) wouldn't fit in their glove box
  ([1:01:56]).
  This one has to fit in the glove box and dispense three different solids as a function of time. Today a person
  comes back about every hour to add a little powder by hand. Nobody can add a tiny amount every few seconds, around
  the clock, and accurately, so the doser makes continuous dosing possible and opens up chemistry that isn't feasible
  by hand ([24:42]).
- **Audience.** HIYER students, plus the faculty and other students who are invited. Mostly mechanical engineers, who
  won't know why powder dosing matters, what self-driving labs are, or the chemistry problem ([21:19], [22:00], [23:12]). The
  lab's poster downstairs got noticed because it was "a bush with berries, but not very many thorns": little jargon,
  little text ([23:12]).
- **Suggested flow.** The chemistry problem, then how chemists do it now (manual, about hourly) next to continuous
  automated dosing, as a simple 2D diagram or pictograph with a timeline. Then "yes, there are systems for this, but
  they're expensive and don't work well" (the curated "why didn't you just buy one?" comparison figure, reused as is),
  then this design, as a labeled render ([24:42], [36:21], [40:15]-[41:07], [47:10]-[47:52]).
- **Generative prototyping, not generative CAD.** CAD is one part of prototyping. Prototyping also brings in
  simulations, electronics, the full system design and physical tests. Sterling is starting to use "generative
  prototyping" as a term ([19:20]-[19:59]).
- **Show the student's role through prompts.** Show a first design, how the student guided it to later designs, and
  an example prompt with what came out. Use one characteristic prompt, shortened with ellipses, in a simplified view
  made for presenting rather than a GitHub screenshot ([27:22], [30:09]-[31:36]).
- **Animations first, then static figures.** Sterling asked Claude for animated visualizations as the starting
  point for the static figures, because "you are more likely to come up with something higher quality under the
  constraints of an animated visualization over a static image" ([43:11]). His 21:54 comment on PR 227 also plans a
  QR code to a YouTube playlist of them.
- **Show the animation's stages as a still figure.** People reading the printed poster won't see the animation, so
  show its steps ([03:00]).
- **Surprise and delight.** The Better Poster idea of a small playful touch ([48:31]). The Star Trek "final frontier"
  theme of the single-auger poster (AI agents struggling with spatial reasoning) no longer fits ([48:31]).
- **Template and size.** Throw away the HIYER template; its slide size is fine ([04:40]-[04:45]). The slide's custom
  size looked too small to be the printed size, so the student will email HIYER for the maximum length and width
  ([37:45]-[38:40]). HIYER asks for the program to be acknowledged ([58:30]).
- **Authors** ([58:38]-[1:01:56]): the student first, Phil Lampkin second to last as a co-author (Sterling last, as
  his 22:10 comment on PR 227 says), with lab members A, B and C in between (B before or after C). Pictures of the
  authors, as on the single-auger poster ([58:49]-[58:53]; the 22:10 comment asks for Philip's headshot). For a later
  paper on the powder doser the list may be shorter, but for now it shows how many people are involved.
- **The Claude sessions.** Keep the poster on PR 227's branch rather than starting a new branch per request
  ([08:17]). Sterling started a session for the five static panels: four in a 2×2 grid, plus a digestible pictograph
  in the bottom left, with surprise-and-delight ideas and Edison for literature ([51:29], [56:21]). The student
  uploaded HIYER's poster handout without a prompt, so that session isn't distracted by the rubric. Rubric items such
  as a caption on every figure come afterwards ([55:49], [57:45]-[57:52]). If the HTML output needs many small
  changes, rebuild it in PowerPoint from its static assets ([54:25]).
- **Timeline.** The poster goes to BYU print services by the last day of class (next Thursday, the student said) and
  is presented during finals week. They plan to meet again next week about the second draft ([49:12]-[49:37]).

## Other follow-ups

- **Tri-auger design review, next Tuesday.** Sterling hadn't heard of it. He asked for an issue with context (how
  design reviews normally go) and a PR, so he can look at things in advance ([1:03:01]-[1:03:40]). The existing
  design-reviews issue (191) is about the existing doser, so Sterling left a placeholder, which is issue 228, opened
  at 22:16 UTC ([1:04:22]-[1:05:29]). The student will
  bring an exploded render down to the hardware, a parts list, and talking points ([1:03:28], [1:06:05]). Sterling
  wants Phil Lampkin's time on it to be worthwhile, since there is no physical prototype yet ([1:04:43]).
- **Single-auger manuscript and project page.** Sterling asked the student to look over the powder doser project page
  and the manuscript on the single-auger doser, mainly for anything egregious, and to leave feedback as comments
  ([1:07:42]-[1:12:00]).
- **Working with Claude.** Lazy prompts are fine. For thorough work, tell Claude to plan ahead and use a long time
  budget ("make sure that you're doing three hours' worth of work"). The GitHub Actions sessions can run for up to six
  hours ([49:51]-[50:46], [57:00]-[57:15]).

---

**[00:02] Student:** Obviously, this doesn't have software integrated yet, and so at this point in the research I don't have a lot of data from the optimization stuff or anything. So this is mostly just going to be a figures poster, showing renders and stuff: this is kind of what we're trying to build, first off.

**[00:19] Sterling:** Could you present it or something?

**[00:21] Student:** Yeah, present it, actually. I'm just going to do this. Oh, there we go.

**[00:27] Sterling:** Cool.

**[00:31] Student:** So maybe I could kind of explain my thinking, and then I really need feedback. I'm hoping [for] a lot of changes. So my intro is kind of this idea of, okay, this is answering more of the what and the why, which probably needs some adjustment: we're working with AI capabilities to iterate on this doser. I mention what the first iteration looked like, to see where we're going from there, and kind of explain: well, we have this doser, but it is kind of slow. Honestly, it's really inexpensive, but we want to not have so much manual work, you know, having to switch augers and things like that. So that's the introduction and the why we're doing this iteration.

Method is like, okay, let's prompt AI, let's experiment with those tools, we're going to use those tools to get a design that's ready for prototyping. And then here's my model. It's the labeled render that we had it make. It's very similar to the other poster: I had it make this [figure of the] functionality, since it works in a really similar manner, just with three units. As for other material, I thought maybe a QR code: I made an animated render that shows how it would work, and I thought I could include that. And then my future work would be, okay, then we have to get software on it, and use the optimization to make sure this is something that works really efficiently. So that's the current layout, but I'd be open to [changes].

**[01:47] Sterling:** Cool. Yeah, I think this is good. I think once you watch this last video... and I probably should put this... did you watch either of these?

**[02:03] Student:** I watched, yeah, whatever the first link was. I clicked on the links above them, so I don't know which one, but it was the...

**[02:13] Sterling:** Let me know if...

**[02:13] Student:** They look really similar, so I'm not sure.

**[02:16] Sterling:** Does this look familiar?

*[A video plays: "Every [year, scientists] flock to these giant academic [conferences]..."]*

**[02:20] Student:** Yeah, that's [the one I watched].

**[02:21] Sterling:** And then, when you get a chance, watch this. And it's not about... it's never about templates. You can make a terrible poster with a great template. But some templates lend themselves to certain principles of communication more than others.

**[02:46] Student:** Yeah, like the one in the video I did watch blew my mind, where it was just: put all of your stuff in this one column, and then a really succinct [summary] over here, and then just a one-liner in the middle. That's not what I thought [a poster was]. And so for this...

**[03:00] Sterling:** Yes, okay, this is the... yep. So some of the things I like: I like this render visualization, in large part because that's what you had a really direct hand in making, and I think people can appreciate that. Let me get to this one real quick.

For one of these, I think it would be worth showing... like, this will come across in the animation, but people who look at the poster are not going to see the animation, for one reason or another. So you can show the stages, the steps, sort of thing. Let me send this over to you.

**[04:17] Sterling:** [I'm sending it in an] email. Oh, did they specify landscape versus portrait?

**[04:35] Student:** They gave us the slide template. We can add anything on the slide, but they said that the slide is sized for how it will be printed.

**[04:40] Sterling:** Did they give you a template?

**[04:41] Student:** Yeah.

**[04:42] Sterling:** Okay, throw away the template.

**[04:43] Student:** Okay.

**[04:44] Sterling:** And we'll start from...

**[04:45] Student:** Okay. But I think the size of that slide is good. So I'll probably delete the template, but that's how it will be printed: the whole landscape, in that format.

**[04:53] Sterling:** Okay, sounds good. And that's not meant as an offense, but just as...

**[04:59] Student:** Well, that's what the video said, too: most templates are...

**[05:03] Sterling:** So I think that's great.

*[05:25-07:48: opening the draft from SharePoint in desktop PowerPoint and saving a copy; screen navigation, left out.]*

**[08:03] Sterling:** I think you've made the GitHub issue and stuff.

**[08:06] Student:** Yeah, it's going to be there. I think I linked it in Slack.

**[08:17] Sterling:** I'm going to make a pull request. Mostly because the files are going to be the same, so rather than make a new file versioning system every time, we're kind of pinning it to the same set of files.

**[08:33] Student:** Okay.

**[08:34] Sterling:** Like, that's the branch. So now, every time we do a Claude ping here, it's going to make a new branch. I think Claude's pretty smart, where it goes and looks at the prior branches, but it's kind of constantly [making new ones]. So we'll just edit the one in the existing branch. The state of these files will be updated: it'll look at this specific file system every time it's making changes, rather than making a new version of all the files. Not a big deal here, but it's kind of a [subtle] point, so I'm pointing it out.

**[11:11] Sterling:** I was looking for a prompt that I wrote somewhere. So I made this issue where I gave it basically all the stuff that I had sent over to you, and then asked it to fetch it and get the transcript, and kind of make something that Claude can look at, just to double-check on things.

**[12:31] Sterling:** So with this, we're going to make this... this is your new PowerPoint file for making the poster. What are we calling this, a three-auger or what?

**[12:50] Student:** Yeah, that's probably a good thing to [land] on. I've been calling it a three-auger design or a tri-star design.

**[14:21] Sterling:** So for this main message: if you go back to your current draft, "Programmable multi-auger powder doser [dispenser] for self-driving labs". It's descriptive, but let's turn that into a message. If there's one thing that somebody takes away from this... if you wanted people to remember one sentence from your poster presentation, what would that be, honing in on your three-auger design?

**[14:56] Student:** Yeah, that's a good question. I want to highlight something about how it reduces the need for manual intervention. How do you word that succinctly? Also, I don't know how much to reference the fact that it iterates on the old doser, to say it's more of an iteration than a new thing, if that makes sense. I don't know how to include that. How do you get this into one sentence? Would it be something like "addressing the powder dosing bottleneck with a three-auger design", kind of in that realm? Would that be more what we're looking for?

**[16:07] Sterling:** I think the thing that comes to mind for this one is... we probably wouldn't be doing this without that collaboration up at the U. It's not that it wouldn't be a worthwhile endeavor, but we have been putting a lot of effort into the carousel and multi-dosers and that sort of thing, whereas with this one, we could in the near term address some of these [needs] at the University of Utah. And so for that, I think leaning in on the adaptation of it to this chemistry-specific task, to things that they care about.

**[16:48] Student:** Yeah, okay. So: adapting an inexpensive... essentially adapting this powder doser for applications in self-driving chemistry labs, type of a thing. Is that more along the lines of...?

**[17:21] Sterling:** Yeah, and this one is still a description, not a message.

**[17:26] Student:** Okay, so message, when you say that, you mean...?

**[17:29] Sterling:** A full sentence.

**[17:33] Student:** So like with the doser one, the message was, [engineers] still have job security, because [the agents didn't solve all of it].

**[17:40] Sterling:** Yeah: "it helped us, but we have job security." And that one has a little bit of a hook into it.

**[17:51] Student:** Yeah, yeah.

**[17:51] Sterling:** That was one of the things we could kind of emphasize.

**[17:54] Student:** Okay, okay.

**[17:54] Sterling:** And then "the best powder dispenser". Maybe it wasn't clear here, but "maybe it's the best powder dispenser". Or at least people say, "is it really the best powder dispenser?" Well, we did say "maybe".

**[18:04] Student:** Yeah, okay. So that shifts my brain a little bit. Let's do some thinking on this. Would we want to highlight how there can be crossover in this process between multiple applications? Would that be more of the message? Essentially, applications of a materials research lab: powder dispensing in a materials research lab could have, or allow for, such and such in other kinds of labs. Would that be more of a message?

**[18:50] Sterling:** Yeah, [we could use] words like "versatile". I think another piece is the generative prototyping: that's something we can kind of lean into.

**[19:18] Student:** Okay. Yeah.

**[19:20] Sterling:** Distinguishing between generative CAD and generative prototyping. CAD is not prototyping; CAD is one element that we often use in a prototyping process.

**[19:30] Student:** Okay. So prototyping is like identifying the parts we want, and running physical tests on [them]...

**[19:43] Sterling:** Yeah: bring in simulations, bring in the electronics, the full systems design. So you could also call it generative systems design, but I think for us, generative prototyping is kind of a key phrase that we [are] start[ing to use].

**[19:58] Student:** That's what we would call it?

**[19:59] Sterling:** Yeah, I'm low-key trying to... I'm starting to coin that term. So: "We generatively prototyped a versatile powder dispens[er]..."

**[20:14] Student:** Or "powder dispenser", and then some kind of message about what this means. Or, that's still kind of what we did, though, right? I'm trying to figure out the message. We'd want to say it allows chemists to do something, or that it provides... we'd want to make some kind of similar claim. Like it could be the latest, greatest thing in chemistry applications, or... Is that still kind of the "what"? There's not a really strong conclusion. So, "we used this thing to do this thing", right?

**[21:19] Sterling:** This first part, right, and this next part: it's part of the message, you know. If somebody's walking by and all they see is "AI agents helped us design the best powder dispenser", they can quickly decide: okay, do I want to look at something that involves the use of agents, and powder? Is powder dosing something relevant to me? And also, "oh, I wouldn't have expected agents to be able to design something", and it's mechanical engineering. So, thinking about the audience, which is really where I should have started.

**[22:00] Sterling:** This is the HIYER class. It will probably be mostly HIYER students, and probably some other people that come in: faculty and other students get invited. [...]

**[22:45] Student:** So is this second part usually a "but" statement? Or not necessarily? Like, there's a little bit of a hook there.

**[22:58] Sterling:** So I think that it's actually interesting. A lot of people have talked... There's a version of this downstairs, right?

**[23:05] Student:** Yes.

**[23:06] Sterling:** A vertical one, because we figured out, oh, we actually need it to be vertical.

**[23:11] Student:** Yeah.

**[23:12] Sterling:** I think it's this one. A lot of people have mentioned, "oh yeah, I saw this poster downstairs, you're doing stuff with generative CAD". A surprising number of people have just let me know, "oh yeah, I saw your poster", "I saw the lab poster here". I think that speaks to the idea that this message caught people's attention, because it's a lot of mechanical engineers walking by. Compare this with your typical, really jargon-heavy poster with really small text: that wall of text is the bush with thorns. When people walk by this, they see a bush with berries, but not very many thorns. I didn't know this in advance, but I'm pleasantly surprised by how many people have noticed that.

So, audience-wise, if that's your audience: they're not going to be people who know why we care about powder dosing. They're not going to be familiar with [autonomous] science necessarily, or self-driving labs. They're not even going to have any appreciation for the chemistry problem that Phil Lampkin and others are tackling at the U, partly because I also don't have too deep an appreciation of that one, but we can go [there].

**[24:42] Sterling:** So it could be worth leaning into that aspect a little bit more, and trying to pull in why we care about it from the chemistry application. Which kind of goes back to: okay, if the group's already working on multi-doser setups with more than three augers, why are we doing this one specifically? There's a space requirement: I think they're doing it in the glove box, so for this to fit in the glove box, and then to be able to dispense three unique solids as a function of time. And the traditional process is somebody comes back every hour to manually put a little bit in. And so a visualization that helps contrast: here's what they're currently doing, which is labor-intensive, having to come back, very tedious and manual, and they can't explore as interesting scientific questions, because they won't have somebody just sit there 24/7 to do a tiny bit more powder every three seconds. And it would be very difficult for a person to dispense that accurately.

So that kind of gets into... you can imagine a panel figure: here's the normal approach, a visualization of somebody dosing it, with maybe a little timeline, like every hour, but now we can do continuous dosing [for] this particular chemistry problem. And so it might start off even before that: here's the chemistry problem, and here's how they're normally doing this chemistry problem, and what we're building to. If you go back to your version: this would be the right-hand side of that, the traditional, manual, tedious method [on the left]. So then from there, maybe even in between, is this one: yes, there are systems to do this. It's like, okay, here's this chemistry problem we need to tackle. [The systems for it are] really expensive, and the things that are out there don't work well. Here's our solution for this particular chemistry problem, which is much lower cost and has these features.

**[27:22] Sterling:** And then from there, I think... let's see, "rendering first Claude concept"... Yeah, I think this is one where you could then have some things that are more about your role in the process: here's the first design, here's how I guided it towards later designs. I think it'd be good to have some examples of prompts that you made for this: where we were starting, what the prompt was, and what came out of that.

**[27:55] Sterling:** Going back to this, I'll just show you a quick snippet of it. Let's go with this one. Okay, here's a prompt. You're getting a sense of the [loop]: here are all the things that it's looking at, the gauges and things, and all the tools it's calling, all the things it's looking at on its way to making some reply. It's transcribing video, it's reading values off of the screen that we haven't automated yet.

*[29:39-29:50: a few words, [unclear].]*

**[30:09] Sterling:** So you obviously won't be able to do [that on a poster]. I mean, you could have a link to a video like this, but you could have something visual, like a static image, that shows that kind of progression: I had some prompt, Claude called tools with it, to make some output. So, do I want to actually include that prompt? Because that might be a lot of words. This one might have been the full prompt, but for a lot of these, you don't have to do it verbatim: you can use ellipses, and you can do some [abbreviation] and stuff. And that's where you might only have one characteristic prompt that you put on there.

**[31:08] Student:** Okay. And would you say, just write that on there, or take screenshots from GitHub with a simplified version of it?

**[31:14] Sterling:** I was doing screenshots a lot of the time, but it's just not as [clear]. This is kind of what I came up with: it isn't what you'd see in GitHub, but it was a lot easier to present. So it's making a simplified version of what you'd see.

**[31:32] Student:** Okay. And did you just ask Claude to do that for you?

**[31:36] Sterling:** Yeah. And you can... this is one we're [reviewing]. I could also...

**[32:01] Student:** Okay, I just had a thought. As far as the message goes, what if it was something like "Our generatively prototyped three-auger powder dispenser could be the answer to chemists' prayers", or something like that? Or "it could be the latest and greatest in chemistry labs", that type of thing, to highlight that crossover: oh, we designed [it for] a research lab, but it has a really interesting application in another setting.

**[32:28] Sterling:** Yeah.

**[32:29] Student:** Would that be more of a message?

**[32:30] Sterling:** Yeah, yeah, I think so. You know, I like that kind of thing, because I think there's some colloquial way of describing it, that aspect... I'm just going to take a paper out and start jotting [these] down.

*[33:40-36:20: mostly quiet while Sterling writes; a few words, [unclear].]*

**[35:33] Sterling:** I don't know, what else did we talk about?

**[36:21] Sterling:** How do you feel about using this one, "why didn't you just buy one?", to motivate the...

**[36:27] Student:** Yeah, that's really good. Like the very same figure, you're saying?

**[36:34] Sterling:** Yeah, I think that one's kind of off the shelf for what we could use and talk about.

**[36:42] Student:** I tried to create another similar one with Claude when I was making posters. It was not good. [That one's] probably the best.

**[36:49] Sterling:** Yeah, we pretty manually curated this one. Could you pull up the directions from HIYER, around poster limits, if that makes sense?

**[37:18] Student:** Oh yeah, honestly, there weren't many. What I do have is... I don't even think the PowerPoint's helpful.

**[37:31] Sterling:** The poster handout, too.

**[37:32] Student:** The handout, yeah. This was like the worksheet, but this was just generally what's going to go on there. And then the only other thing that they gave us... this is, I guess, the closest thing to a rubric.

**[37:45] Sterling:** Yeah, they didn't give a... go down a little bit. Okay, if you could maybe go down all the way to the [end]... Could you send an email or a message or something, probably to [the HIYER contact], I'm guessing, asking about the max length and width of the posters?

**[38:08] Student:** Yes. I mean, I do know that this slide is already formatted to the correct dimensions.

**[38:20] Sterling:** Right, right. I don't know... I can see if you go to Design, I think, and then [Slide Size]. Oh yeah, it's custom. So 20... oh. That's tiny, right? That can't be right.

**[38:38] Student:** Yeah, there's no way. Okay, I'll email.

**[38:40] Sterling:** Yeah, if you could email... That's like, that big. That's tiny. Yeah, it'd be good to ask: maximum length and width, or poster size.

**[40:08] Student:** And then you would suggest just using this as my new template, then?

**[40:13] Sterling:** Yeah, yeah, I would start just by throwing the content in there.

**[40:15] Student:** Throwing some stuff in there? Yeah. So the flow would be: this figure would probably stay where it is, just about, and then we would go to... no, no, no, we would start with the chemistry problem, then to here, then my model, and then...

**[40:34] Sterling:** Maybe this... wait, let's see. Yeah, yeah: your model, and the traditional versus the new design.

**[40:43] Student:** Like the old doser versus the...?

**[40:45] Sterling:** More like the traditional, manual chemistry problem.

**[40:49] Student:** Oh, gotcha, gotcha. So show that, in addition to what would be up here.

**[40:58] Sterling:** Yeah. I think for this one, it would actually be trying to motivate the chemistry a little bit, and dig in.

**[41:07] Student:** Oh, I see what you're saying. So it's: this is the chemistry problem, here's how chemists currently address that problem, this is what we want to do, and this is our solution to that problem.

**[41:17] Sterling:** Yeah.

**[41:18] Student:** Yes. And then this one would probably be on the generative prototyping side of things, something that's...

**[41:23] Sterling:** With the prompt.

**[41:24] Student:** The prompt and the...

**[41:26] Sterling:** Okay.

*[41:27-43:10: quiet while Sterling types a comment on PR 227.]*

**[43:11] Sterling:** *(typing)* "...you are more likely to come up with something higher quality under the constraints of an animated visualization over a static image." Probably, because I think it's going to be confused: why are you asking for an animated visualization, if it's a poster? Because you're going to do better with an animated visualization.

**[44:21] Sterling:** We're also [going to] CC Philip Lampkin.

**[44:24] Student:** That'd be great, yeah. That'd be awesome.

**[44:29] Sterling:** We'll start with that. I might tag him later. He'll get back pretty fast, and I think he'll see all of the updates to this. Oh yeah, we might want to... hold on, let's see. Anyway, we could open a second PR. I just don't want to inundate him.

**[44:56] Student:** Right.

**[45:09] Sterling:** Does that start to feel a little...? Yeah, yeah, that's a much clearer layout. So, [I] ran that comment. Yeah, I just ran it.

**[45:19] Student:** So I'll get in there and look at all those things it comes up with, and then I can probably further prompt it if I need some other stuff down here. So I will...

**[45:33] Sterling:** And you can think a little bit about what this might look like. And this needs to be something very tied to... Is that kind of what the idea is there? This is sort of the... It's kind of on the hook side: "Robot only: bad. Robot plus person..." We did a generative CAD thing, which does kind of reflect this main message of "engineers still have job security", because look what happens when we only have the agent, but when we used both, we were able to come up with something. Is it going to be something very similar to my [LPBF one], kind of like what's currently happening? Oh, you know what? Yeah, yeah. Which maybe begs the question... it could be a really simplified version of that.

**[46:32] Sterling:** Yeah, that's a really good point. I think that's the sort of thing that could fit in there, especially if the message... It seems like these are kind of the same. Yeah, I'm glad you got that. In particular, "the answer to a chemist's prayer": that idea that this is really helping chemists in a significant way. So: here's what chemists normally do for this thing, and here's what we can kind of supercharge with this one.

**[47:10] Student:** Yeah, that basically sounds like the third panel, doesn't it? So this would just be a little more depth. I probably wouldn't want to necessarily include a figure of my doser yet here, would I? Would I want to leave that for here? Could I put one here, and then more of a labeled [one] here? I could picture more of a diagram of what's happening...

**[47:35] Sterling:** You'll probably have a couple of places in here that have an actual diagram. Here, yeah: like a 2D, just some kind of simple visualization.

**[47:48] Student:** Okay, as opposed to the labeled renders and stuff.

**[47:52] Sterling:** Yeah. But I do think you should have a labeled render for this bit.

**[47:56] Student:** Okay, I think that does give me a good amount to work with. I will make a new one. Oh, and then, is this something to do, too? I was reading through some of these slides: do I want some kind of [unclear] figure? This might only be in that other video. Did it talk about sprinkling magic or something? Like a unicorn poster, or what? There's a thing about unicorn posters.

**[48:31] Sterling:** It's probably in here somewhere. Oh, yeah: "Surprise and Delight". Okay. So once you get here, there are just little things that you can do. Like, this one is all about pathogens, and instead of bullet points, it has pathogens for the bullet points. And there's a Star Trek [one], about how AI agents really struggle with spatial reasoning, which I can no longer say. Clearly that was not the final AI frontier.

**[49:12] Student:** We moved on. Okay, so maybe that's [it for now]. And then maybe you would have a minute again to talk next week about the second draft, and we could [go over it] a little bit and make some last adjustments.

**[49:24] Sterling:** Yeah, sounds good. Keep in mind when you need to get it to BYU print services.

**[49:29] Student:** Yeah, I think it needs to be submitted by the last day of class, and then they'll print, and we present them during finals week.

**[49:36] Sterling:** I see, okay, that makes sense.

**[49:37] Student:** So I have until next Thursday. [...] And then maybe we can meet Tuesday, Wednesday or Thursday, somewhere in there. Do you want me to reach out to you next time, and then we can just meet up?

**[49:51] Sterling:** Yeah. And I'd say, feel free to make lazy prompts, just periodically, on things. Like if you did... oh, this gets into segmenting your focus, for things like this where I know it might take some time to do it well. Sometimes I'll say, "Claude, plan ahead so that you're going to take three hours. I know there's at least three hours of work on this particular project. Make a thorough plan, and make sure that you're doing three hours' worth of work on this thing before you get back to me."

**[50:42] Student:** Oh, like ask Claude to specifically...?

**[50:44] Sterling:** [Be] really thorough.

**[50:45] Student:** Okay.

**[50:46] Sterling:** Because if it knows it has permission, and it's actually instructed to do something much more thorough, then you get much better results.

**[50:56] Student:** [unclear] I'd even go as far as to ask it to make a visual organization of this for me, and see how I like it.

**[51:03] Sterling:** Yeah, exactly.

**[51:04] Student:** And, like, pretty much make a poster.

**[51:07] Sterling:** Yeah, yeah, totally. And that's where...

**[51:09] Student:** Sorry, I wrote super sloppy.

**[51:11] Sterling:** No, no. This is where you just tell it this, or give it a picture of this. Yeah, so it's kind of laid out. But it might already come up with something kind of like that. And that's probably what I'll do.

**[51:29] Sterling:** *(typing a prompt)* So: "...[once] all of the prior sessions finish, [take everything] that's available... static..." Vertical... okay, it was pretty similar, with like four things... "digestible [pictograph]"...

*[51:45-53:16: quiet while Sterling types the prompt.]*

**[53:17] Sterling:** I mean, this was literally one of the... I don't know, you read this one, right? But it's kind of... that's the surprise and delight for this poster: okay, Star Trek, the final frontier. And then this is a little rendered comic...

**[53:40] Student:** Did AI do most of this?

**[53:43] Sterling:** This was a lot of manual [work], but there were plenty of Claude pings on the way. Oh yeah, that got hidden for whatever reason. Yeah, it heavily leaned on human: probably 80%, [lab member A] and I sitting down [working on] the poster, [deciding] what actually made it in the end.

**[54:06] Student:** Does this just help me visualize, or should I actually use [it]...?

**[54:09] Sterling:** We may very well just recreate everything, but things are so much better than when we initially made this. See what it comes up with, and just tweak it as we need to.

**[54:21] Student:** Can I get what it's going to give me into a PowerPoint slide that I can then adjust?

**[54:25] Sterling:** I would see what it gives you. And if you feel like you can prompt it to fine-tune it with what you want, just use that: it doesn't matter if we have it in HTML format, because we're going to print it. But if there's going to be a ton of little tweaks and other things, and it's going to start becoming really painful, then just recreate it. It should have the static assets in here, so that you can pull over the assets, but you'll literally have to recreate it in PowerPoint, probably just copy-pasting.

**[55:49] Sterling:** Yeah, and I'll go back after it makes this, and give it these items: like it says, every figure's got to have a caption, and every...

**[56:00] Sterling:** Oh, could you actually upload this to that same PR 227? You can just upload the PDF.

**[56:21] Sterling:** So this is kind of an example of me starting to do multi-agent and parallel sessions: "once all of these other ones have finished", which will probably take 30 to 40 minutes, "take everything that's available, create five static panels, the four stacked ones in a 2×2 grid, [and in] the bottom left a digestible pictograph; come up with surprise and delight ideas; plan ahead so you'll use your remaining time", so six hours minus however long the other sessions took to complete. "Refer back to these videos and principles, and then use Edison Scientific for literature search", and it's kind of like a second opinion.

**[57:00] Student:** Did you specify how much time you wanted [it] to take already?

**[57:02] Sterling:** It should know that it's six hours.

**[57:05] Student:** Okay.

**[57:07] Sterling:** I think because I have a custom instruction.

**[57:09] Student:** Oh, that's like a max?

**[57:10] Sterling:** Yeah, that's on the GitHub Actions side, the automated runners.

**[57:14] Student:** Gotcha.

**[57:15] Sterling:** So it should recognize that.

**[57:45] Student:** Should I just prompt it and say, "okay, now when you're done, look at this rubric", type of thing?

**[57:52] Sterling:** Let's just have you upload it for now, without a Claude prompt, because I kind of don't want it to get distracted by those requirements. I want it to focus first on just making it really solid. I know most of them will probably come [through] already. Yeah, let me just glance at this again. Yeah, these are good. Yeah, we might need to...

**[58:30] Student:** Yeah, it wants us to acknowledge the HIYER program and stuff.

**[58:35] Sterling:** Okay, yeah, that's kind of [for] later.

**[58:38] Student:** Should I put Philip on there as an acknowledgement?

**[58:40] Sterling:** Oh, totally. No, actually, he might be a...

**[58:42] Student:** Or an author, or what?

**[58:44] Sterling:** Probably a co-author on that poster.

**[58:45] Student:** Co-author?

**[58:46] Sterling:** Yeah, I think so. Yeah, let's include him as a co-author.

**[58:49] Student:** Do you like the picture thing, like you did on that other poster, or just names?

**[58:53] Sterling:** The pictures, [yes]. And then, let's see. That's good.

**[59:46] Student:** In the template, it said you can change titles to anything you want for your project.

**[59:56] Sterling:** I think we'll be okay without...

**[1:00:01] Student:** Without labeling them at all?

**[1:00:02] Sterling:** Yeah. It's going to be obvious. At the very least, if there's someone who's really [strict]... and also, [the HIYER contact]'s awesome.

**[1:00:17] Student:** Yeah.

**[1:00:19] Sterling:** I don't anticipate any trouble, but [if] you feel like there's a big [problem, let me know].

**[1:00:26] Student:** Yeah.

**[1:00:27] Sterling:** Okay. And overall, what we come up with is going to be very in line with these principles. How about other authors on that? Definitely [lab member A], because this underlying [work] is his stuff, right?

**[1:00:42] Student:** I don't know about [lab member B], who's really only printed parts. We haven't even printed any parts for this.

**[1:00:49] Sterling:** Right, right.

**[1:00:50] Student:** He's been involved in the discussion, [but] hasn't really done the design.

**[1:00:55] Sterling:** [Lab member B], you could... if [lab member B] hasn't been directly printing parts specific to the... well, actually, he probably will be, in a few [weeks], I think.

**[1:01:07] Student:** Yeah.

**[1:01:08] Sterling:** So, [lab member B], you could... I'll leave that one up to you. It could be an acknowledgement or an author. It's not a big deal for the poster.

**[1:01:15] Student:** Yeah, why not? Is it a big deal for...?

**[1:01:17] Sterling:** Chances are he's going to get more involved with it as we go. So given that, I would say, yeah, include [lab member B].

[...]

**[1:01:32] Sterling:** So yeah, I would include these four. I would add Philip, second to last. And then, because you're focusing on the three-doser thing, you can put yours first. And then you would probably put [lab member B] after [lab member C], maybe? Before or after [lab member C].

**[1:01:55] Student:** I've never met [lab member C].

**[1:01:56] Sterling:** [Lab member C]'s not on the project anymore, but he did a lot in terms of the electronics, PCB stuff. And then there comes a point, really, when we finally do publish on the powder dosing stuff, that we won't necessarily always be including all of these people. But for now, where there's not a [publication], it doesn't hurt to show that more people are involved, and you can clearly [say]: these people worked on the original doser, [lab member A]'s working on a big carousel version that wouldn't fit in this glove box, and [you were] really driving the tri-auger for Philip's application.

**[1:02:52] Student:** That sounds good. Okay, on that note, what should I come prepared with for this design review on Tuesday?

**[1:03:01] Sterling:** Wait, design review? [Separate] from the poster? What's that?

**[1:03:07] Student:** Yeah, we're planning a review for this, so we can start printing and making it. I don't even know that everyone... I mean, I think we already got it on your schedule, that would be awesome. But mostly just to make sure... I guess I've never participated in a formal design review before, so I don't know if we just want a parts list, or...

**[1:03:27] Sterling:** I don't either.

**[1:03:28] Student:** I'm thinking I'll make an exploded render of this, so we see every part, down to the hardware, for what's needed. And then we just [bring] some talking points, like "have we thought about this?"

**[1:03:40] Sterling:** If you could, if there's not one already, make an issue and have [Claude] create a pull request. Or at the very least, just make an issue: "we're meeting next Tuesday to do a design review", and include any other context, like, how do design reviews normally go? Honestly, so I can look at it and see some things in advance.

**[1:04:05] Student:** Okay. I still have to understand the pull request thing. Would you go into the issue... like, we have a design reviews issue: would you create a pull request within that issue for this specific thing, or...?

**[1:04:22] Sterling:** This one? I guess, if you look at the title, it might be more for the existing [doser].

**[1:04:33] Student:** It might be a different thing.

**[1:04:36] Sterling:** Okay. So is there a specific one for it?

**[1:04:38] Student:** I don't think so.

**[1:04:39] Sterling:** And on Tuesday, is it specifically about the...?

**[1:04:41] Student:** It's this one, yeah.

**[1:04:43] Sterling:** Okay. Let's try this three-auger one. Did Philip get back to us? Or maybe I didn't... "tri-doser"... No, okay. Let's see... I also want to make sure it's worth his time, you know, because really, it's not like we have a physical thing; it's just "this is what we want to build".

**[1:05:16] Student:** We really need him to ask the questions, like, "yes, this would work for this reason in our setting", or not.

**[1:05:29] Sterling:** Let's see. I'll leave it here for now, just as kind of a placeholder.

**[1:06:05] Student:** Yeah, and I'll just do that: pull in the design reviews... I already have [an] exploded render, actually, so pull that in here: materials that would be useful for it, type thing. I could work on that.

**[1:07:08] Sterling:** Oh, except I edited the comment, so that's not going to [run]... All right.

**[1:07:33] Student:** Yeah, that sounds good. [...]

**[1:07:42] Sterling:** I would appreciate it if you could look at the project page for the powder doser, kind of back to the manuscript, and the powder doser project page. [If] you take a quick look at this link, it could just be "yeah, I didn't see anything egregious that looks terrible or weird". That would be enough, but...

**[1:08:26] Student:** You mean, just making sure that my stuff's fitting within the context of this, or...?

**[1:08:32] Sterling:** More so on the original powder doser: the manuscript, where we'll have the single-auger powder doser. So, separate from the tri-auger design stuff you're doing. This is probably what's going to go into the manuscript: everything here, for this original [doser].

**[1:08:52] Student:** Oh, you're saying review the paper that's about to go out?

**[1:08:56] Sterling:** The paper, yeah.

**[1:08:57] Student:** Okay, okay.

**[1:08:58] Sterling:** Yeah, and maybe, actually, even better than this one would be...

**[1:09:07] Student:** And who should I report to on that? [Lab member A], or...?

**[1:09:10] Sterling:** It can be on the... or just make comments on there. That one's just submitted... 27th November, which was... I think it's this one. Yeah, let me do this.

**[1:11:33] Sterling:** Yeah, so looking through this, basically...

**[1:11:41] Student:** [A] dual function: catching me up, probably, on things I still don't know, and also looking for some things.

**[1:11:47] Sterling:** Yeah. So that's... [let me copy the link].

**[1:11:54] Student:** And just to clarify, you were kind of wanting feedback on it?

**[1:12:00] Sterling:** Yeah, feedback. Yeah.

[...]
