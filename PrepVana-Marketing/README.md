# PrepVana: marketing kit

PrepVana is a daily, step-by-step study app for interviews, government-job exams and school
subjects. Ten minutes a day. **Try it free on the web: https://getprepvana-app.vercel.app**

> PrepVana is not yet public on Google Play. Don't write "Free on Google Play" until it is.

**New here? Read [`PROJECT_CONTEXT.md`](PROJECT_CONTEXT.md) first.**

| Folder | What |
|---|---|
| `posts/landscape/`, `posts/portrait/` | 10 social posts in each shape (1920 × 1080 and 1080 × 1920) |
| `videos/landscape/`, `videos/portrait/` | 10 videos in each shape (12 to 15 s, 30 fps, original music) |
| `captures/phone/` | App screens the art is built from, rendered from the app's own code with sample data |
| `PROJECT_CONTEXT.md` | Facts, brand, voice and formats for making new assets |

## Posts

| File | Post | Suggested caption |
|---|---|---|
| 01_meet_prepvana | What PrepVana is | Meet PrepVana: ten minutes a day, interview-ready. |
| 02_daily_challenge | Daily challenge | 7 questions. Same set for everyone. Done today's? |
| 03_job_roles | Job roles | 37 job roles, from full-stack to DevOps. Which is yours? |
| 04_junior_to_staff | Levels | Junior or Staff? Start where you are. |
| 05_learn_by_quiz | Answer explanations | Right or wrong, you find out why. |
| 06_govt_exams | Government-job exam prep | Preparing for a govt job? Practise a little daily. (Independent study app, not a government app.) |
| 07_school | Class 9 to 12 | Short lessons and quizzes for Class 9 to 12. |
| 08_streaks | Streak and badges | A little every day adds up. How long is your streak? 🔥 |
| 09_eight_languages | Languages | The app's screens come in 8 languages. No account needed. |
| 10_which_one | Poll | What are you preparing for? A, B, C or D? 👇 |

Add the link to every caption: https://getprepvana-app.vercel.app

## Videos

Landscape for YouTube, X and Facebook; portrait for Reels, Shorts and TikTok.

| File | Video | Suggested caption |
|---|---|---|
| 01-meet-prepvana.mp4 | Pick a track, read, quiz | Interview soon? Ten minutes a day helps. |
| 02-daily-habit.mp4 | Challenge, answer, streak | 10 minutes. That is the whole habit. |
| 03-job-roles.mp4 | Roles, chapters, practice | What job do you want? Start with the role. |
| 04-junior-to-staff.mp4 | Flutter track by level | Junior or Staff? Start at your level. |
| 05-can-you-answer.mp4 | A quiz question and its answer | Quick one: how does Flutter draw its UI? 👇 |
| 06-govt-exams.mp4 | Government-job exam tracks | Preparing for a govt job? (Independent study app, not a government app.) |
| 07-school.mp4 | School subjects and a model paper | Exams coming? Class 9 to 12. |
| 08-streak.mp4 | The streak | Day 1 is easy. Can you make it to day 13? |
| 09-mistakes.mp4 | Learning from mistakes | Got it wrong? Good. Now learn it. |
| 10-big-numbers.mp4 | What's inside | 160+ tracks and 40,000+ questions. |

## Regenerate (in the app repo, `dailymate/`)

```sh
flutter test tool/store/screens            # app screens
python3 tool/marketing/make_marketing.py   # captures, posts, videos (needs Pillow and ffmpeg)
```

Output lands in `build/marketing/PrepVana-Marketing/`.
