# Dec 4, 2026 meeting, part 1: the doser feed model, the KONA DEM-calibration paper, and what to learn next

A redacted copy of the first of three clips from Sterling's meeting with a student on Friday 2026-12-04, recorded on
Google Recorder from 3:43 PM Mountain (22:43 UTC), 23:05 long. This part is about the powder doser. Parts 2 and 3
went on to Caliber and the vertical-lab twin; those have their own drops. Prepared in `sgbaird/byu-finances`
(issue 266).

**Redacted for a public repo.** The student is "Student". Left out: a colleague stopping by with cinnamon rolls
(3:42 to 4:22), a phone call Sterling took (12:58 to 13:54), a thank-you, and the student's schedule. Each cut is
marked `[...]`. Keep it that way in commits, PR comments and READMEs, and don't guess at what was cut.

## Points for follow-up

Times are into the clip. Threads are where each point seems to belong; Sterling's ping says which ones to act on.

1. **Feed model and tapping (0:00, 14:30; issue 210).** Tapping loosens the powder, and the fitted model credits
   mass to the taps, which skews the grams-per-revolution number. The student's proposed fix: once the bulking
   stops, take the two endpoints and use the slope between them, and measure the tap release directly (tap a couple
   of times, then pour it out). The poster that was already submitted shows negative feed factors in some trials,
   from the tapping physics.
2. **The KONA paper is calibration, not property prediction (1:01 to 8:16; PR 196).** El Kassem et al. 2021
   calibrated a LIGGGHTS DEM against auger experiments (bulk density, angle of repose, feed rate) with a DOE of about
   20 simulations and a regression. They fixed some DEM parameters from the literature and varied others (static
   friction, rolling friction, and so on). They report grams per second; our model learns grams per revolution.
   Sterling: "We should definitely try to capture this, and the sources of where these are [from]": the table of
   fixed and varied DEM parameters, with values and sources, because the lab has no experience choosing some of them
   (Young's modulus).
3. **Two-way link (4:22).** More information on the powder helps the calibration, and more calibrations and physical
   experiments say more about the powder properties.
4. **What could be novel (9:22; PR 196, and the TMS abstract on PR 78).** Bayesian optimization instead of DOE, to
   need fewer simulations; many powders instead of the paper's one; automated data collection with easy provenance.
   Friction coefficients and total translational kinetic energy are only found by calibrating a DEM, so a
   data-efficient calibration on any powder is the pitch for the powder-properties symposium.
5. **See-through augers (11:30, 14:00).** Semi-high-speed video of the powder through a transparent auger, which
   might get into electrostatics. The paper also mentions not being able to see how much powder is left.
6. **Where to publish (14:20).** Something this similar in KONA suggests KONA, or a journal close to it.
7. **Particle size (18:09; PR 196 and PR 180).** The DEM runs in the survey don't use a fine enough particle size
   (45 µm), and most don't use the right particle size distribution. The size distribution is one of the most
   interesting properties to learn.
8. **Surface oxidation as a property to learn (19:05 to 21:24).** Simulate oxide formation as a function of
   composition and environment (the lab's air in Utah), on the idea that surface oxides change the friction
   coefficients. Control experiments: dose in an inert environment, expose the powder to air, then dose again in the
   inert environment, so oxidation is the only change.
9. **Repeats across augers (21:24 to 23:05; issue 210, PR 131).** The doser is hard to clean out completely, and most
   experiments span several augers anyway, so rather than insisting on the same auger, run repeats across a few
   separately printed copies of the same auger.

## Transcript

Whisper large-v3, with four weak windows re-run without a prompt, then corrected by hand against Google Recorder's
own transcript. **[Square brackets]** mark words that were changed or added; **(?)** marks a guess. Filler and false
starts were trimmed; "..." marks a dropped fragment. Speakers were labeled by reading; "?" after a name means unsure.

### 0:00 to 1:01: the feed model and tapping

**Student:** There's also tapping, tapping in addition to it spinning, so that it just loosens the powder. And so
that messes with how it fits, because according to this model it will be adding for however many taps it has been.
So this number is actually skewed by that, even though it's not really adding the same amount... This is on, and
tapping just helps get this one. So a more accurate way to do it, really, is to just take these two endpoints when it
stops bulking, like stops the bulking thing, and then just find the slope between those two points. It's just not as
interesting as minimizing the error. And also basically doing that kind of idea for the tapping, where it's like,
okay, since we can measure that, we can tap it a couple times and then pour it out.

### 1:01 to 3:42: the KONA paper calibrates a DEM to auger experiments

**Sterling:** Have you thought about incorporating physics-based simulation, like discrete element modeling?

**Student:** So I read the paper more thoroughly today, the one that we saw that was like, oh, maybe this is what we
want to do. What they essentially do is they did a bunch of auger experiments where they measured the bulk density,
the [angle of repose], and the feed rate. And then what they were actually optimizing was the DEM simulations, to
match their physical results, rather than looking at the physical results and then trying to have good ideas of what
the parameters are for the DEM simulation.

**Sterling:** Oh, wait, wait, wait. Can you say that again? Because I think I just missed it...

**Student:** Yeah. So what we are trying to do is we have the physical model, and we can get some of these numbers,
and then we want to see if we can easily calibrate a DEM.

**Sterling:** Where the DEM has all these physical properties.

**Student:** Yeah. And what they did is they took that data, and then they did a bunch of simulation trials on the
DEM, and then tried to find, like, trained on the DEM to get the physical results. Let me see if I can just pull up
the paper, because what they were trying to make is a calibration.

**Sterling:** Okay, so they were focused on calibration, not on powder properties. It's just that they happened to
use that to get better calibration.

**Student:** Yeah, so they were just making a method for calibrating a DEM simulation to a physical one.

**Sterling:** Still related. Still related, similar.

**Student:** So here is basically theirs. They gathered the reference [data], and then they defined which DEM
[parameters] they wanted to change. Some of them were just based in literature; some of them they were going to be
optimizing over. So an interesting thing we could do: they used DOE, and we could do something similar, but instead
use Bayesian optimization for that.

**Sterling:** Yeah, definitely.

**Student:** And then they did the DOE stuff.

`[...]` (3:42 to 4:22)

### 4:22 to 8:16: what the paper varied, and how our problem differs

**Student:** So then they performed a regression, ran simulations, and then, like, DOE. And then they were done with
their calibration.

**Sterling:** Whereas we could do something similar to this with our thing. There's a two-way thing. The more
information we have on this side can help us with calibration, and the more calibrations or physical experiments we
run, the better we can say things about the powder properties.

**Student:** Yeah, I just don't know how much different what we're doing would be from this, or if we were even
planning to do something more than that. Because these were the parameters that they were changing, these are the
four parameters that they were changing on their DEM, and these were the results that they got, and then they were
just trying to fit the regression to these.

**Sterling:** Do they define what these ones are?

**Student:** They're like friction constants. Oh yeah, right here. This is one of them... I think these are the fixed
ones.

**Sterling (?):** So these are different DEM parameters that you actually need. We should definitely try to capture
this, and the sources of where these are [from]. Because I hadn't thought about using [Young's] modulus (?) and some
of those. We don't have experience with [that] (?). Apparently you need all of these.

**Student:** Yeah, here it is. These were the ones that they varied: auger rotational speed, coefficient of static
friction, coefficient of rolling friction, those things. They do grams per second, so that's how you get the rotation
speed in, whereas the parameter that I was learning was actually grams per revolution: every time you spin it, this
is how much you would expect to come out.

**Sterling:** Yeah, that makes sense. `[...]` And in terms of DEM, there are a bunch of simulations like this that we
could run. So we could run these, and we'd have to put in a bunch of parameters based on what we think our particles
behave like.

**Student:** That's the thing: I don't think we have any more information about any of these properties from using
the auger, [unless] we match the DEM simulation. We find these properties that we couldn't find otherwise, like these
friction coefficients. Nobody knows what [salt's] coefficient (?) is, but they match it until, oh, this is very
accurate to what we see in reality, and then that's the calibration.

### 8:16 to 9:22: Claude's survey on PR 196

**Sterling** (reading the description of powder-doser PR 196): Oh wow, I think this was all one comment, but it looks
like it basically did what [I] was about to say: try every single simulation method we found.

**Student:** Yeah, I saw the scroll bar.

**Sterling:** Yeah, this is one comment, which is the top-level description comment. Oh yeah, KONA? Is that...?

**Student:** I think so.

**Sterling:** And then another big difference: we would be doing this for a lot of different powders. It sounds like
they only did one.

**Student:** Yeah. Oh, and then did we look at...

### 9:22 to 12:58: what could be novel, the TMS abstract, see-through augers

(Sterling's `@claude` request on PR 196 for the KONA paper's cited and citing articles went in at 22:54 UTC, about
11 minutes into this clip.)

**Sterling:** So what could be novel is... one of the things that they do is, based on DOE, they calibrate in 20
simulations. So efficiency is something that's relevant. So in terms of a presentation, if you're writing this:
there's [automated] (?) data collection, with easy data provenance on a lot of these things, and with Bayesian
optimization we can show that we reduce the [number of simulations needed] (?), so [we] can apply these things to
any powder. And I think for the abstract, at least, [the TMS] symposium there, where they are so focused on powder
properties, I think people would be interested in: hey, we've got all these parameters that have physical meaning,
and we could be more data-efficient in collecting data that can help us find good [values]...

**Student:** So, thinking about it, people call it friction, static friction, rolling friction and these sorts of
things, which, if we're talking material properties, might be relevant. But I think the only way people find them is
through DEM and matching the calibration.

**Sterling:** Okay, yeah. So that's kind of just standard.

**Student:** Yeah. And I think there was somewhere else in here that it talks about the TKE, the total kinetic energy
or something. Yeah, that's what it is: the overall translational kinetic energy. Somewhere in here it says something
similar, that nobody computes it, we don't find that experimentally; it's done through the DE[M].

**Sterling:** Yeah, absolutely.

**Student (?):** So I think that could be something: okay, here's this calibration method, using this to find these
properties on any given powder, implemented with Bayesian optimization instead of DOE.

**Sterling:** I think there could be something [said] for recording video of transparent augers, having semi-high-
speed video of the powder as it's falling. Maybe it gets into electrostatics and electrostatic properties a little
bit too.

**Student:** There is another part in there... I think they also mentioned that being an issue, something that they
had to address, because we can't see how much powder is left, or whatever they used. I can't remember where it was,
but that's fine.

`[...]` (12:58 to 13:54)

### 13:54 to 16:20: journals, the poster, and negative feed factors

**Student:** But I think that might also be good. There was something in here I read about visualizing things,
[see]-through augers, that sort of stuff.

**Sterling:** That might be good, be relevant to research in the same way. [I found some journals that might be
publishing options for this kind of thing.] The fact that somebody published something so similar in this journal
indicates this journal, or something close to it, would also be a good destination. *(The bracketed sentence is
from Recorder's transcript; Whisper skipped it.)*

**Student:** I don't know how relevant getting a good model for this is. Useful in some senses. I think it's good for
now. It will always be available.

**Sterling:** It sounds like you already submitted the poster, by the way.

**Student:** Yeah, this poster is already [in]. There are some issues with it. For example, if you look here,
sometimes you get negative numbers because it's trying to just... So this model has errors to it. There are times
when it's fairly accurate, fairly consistent, and other times it's like, why am I getting a feed [factor] (?) of
negative? But it's because of the tapping physics and things like that. *(Whisper heard "feed rate", Recorder "feed
factor".)*

**Sterling:** Yeah, that's interesting.

**Student (?):** But yeah, so where do you want this to go exactly, for the future? What should be the next step here?
Do you want to try doing something similar to what they did, looking at DEM simulations and learning the properties
based on [that]?

### 16:20 to 18:09: LIGGGHTS and calibration parameters in Claude's survey

**Sterling:** And in some sense, this looks like it also found some other papers that it might [use]... You ready for
the jargon? *(Recorder only.)* "[LIGGGHTS] can't run superquadrics. [Yade] cube clumps were used." *(Reading from the
survey.)*

**Student:** So they used [LIGGGHTS] in the [KONA] paper. That was the DEM simulation software.

**Sterling:** Yeah, which seems to be a pretty good and popular one. Let's see. "First choice is... with this kind of
cohesion, calibration parameters, moisture." Okay, so these are different. Okay, I think these are what was shown
below.

### 18:09 to 21:24: particle size distribution, and surface oxidation as a property to learn

**Sterling:** And then one thing for these discrete element model simulations: it's not using a fine enough particle
size for what we're doing, 45 microns. And it's also not using a particle size distribution for most of them, or,
no, maybe it is, but it's not using the right particle size distribution, at the very least. So those are some other
things. Actually, that's maybe where it gets pretty interesting, getting at properties like particle size
distribution.

**Student:** That would be the most relevant one to try to learn, something like that?

**Sterling:** It would be one of the most interesting: particle size distribution. Oxidation, surface oxidation,
would be another really interesting one. Even if it's just, do we notice anything different that would indicate a
difference in surface oxidation, without having to actually expose it to air and then look at it before it goes to
air and then look at it after, like try to do [SEM] or other types... probably not SEM, but surface characterization
techniques.

**Student:** How would we... what sort of data would we try to be training on to get something like that?

**Sterling:** Yeah, I think to some extent...

**Student:** That'd be like composition? Is it chemical?

**Sterling:** For which one? For the surface oxidation? So we'd probably be trying to run simulations related to
oxide formation as a function of composition and environment, Utah's environment, like the [lab] environment sort of
thing. And then I would imagine surface oxides affect the friction coefficients. And so that's about as far as I've
gotten in terms of trying to predict something like that. And there might need to be a lot of control experiments,
like testing in an inert environment without having exposed it to air, so we're pretty sure that the surface
oxidation is very low because we've done everything in an inert environment, and then we expose it to air and then we
do it again in the inert environment.

**Student:** So we dose it in this inert environment, see how it goes out, and be like, okay, and then do that again
after exposing it. And then we could be like, well, the only thing that we believe has changed is [oxidation].

**Sterling:** Exactly.

### 21:24 to 23:05: same auger, or repeats across augers?

**Sterling:** I guess we could use the exact same powder, but take two batches of powder: [one] stays in [the inert
environment] the whole time, this one got exposed to air, and we just run two tests, two different augers over here,
or the same auger. This is where it gets kind of tricky: how many confounding variables do you want to try to fully
lock in?

**Student:** Well, my experience dosing the powders is that it is hard to clean the doser out [completely]. So as long
as we're fairly certain that the printing of the different augers is close... but also it would probably only be
relevant if you were using two different augers, because in most experiments it would be across multiple augers,
if you're testing so many powders and things like that.

**Sterling:** It's a confounding variable, but it's also something that is broadly experienced, and might just
warrant repeats. Rather than "let's use the same auger", it's: well, let's do repeats across a few different augers
that are only different because they've been printed [separately], same physical system.

**Student:** Yeah, yeah, that sounds [good]. `[...]` I can quickly go through other stuff if you would like.

**Sterling:** Yeah, yeah, let's spend a couple minutes on that, and then if you can, walk and talk.

*(The meeting moved on to Caliber and the vertical-lab twin; see those drops.)*
