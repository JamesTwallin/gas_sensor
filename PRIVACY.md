# GasSnifferBuddy privacy policy

Last updated: 1 January 2027 (you can now delete your account and your private
surveys in the app or on the map website; surveys you made public are taken off
the maps and kept)

GasSnifferBuddy is the phone app for a home-built gas detector. It is published
on the App Store and Google Play by Rebel Heat. This policy also covers the
survey map website that uses the same account.

**In short: without an account, everything the app records stays on your phone
unless you choose to share it. If you create an account and turn on uploading,
your surveys, including where each reading was taken, are sent to the project
and used for methane research. The app has no advertising, analytics or
tracking, and nothing is sold.**

## Without an account

This is how the app works unless you create an account.

| What | Why | Where it goes |
|---|---|---|
| **Bluetooth** | To connect to your gas sensor board and receive its readings. | Nowhere. Readings stay on your phone. |
| **Your location** | To tag each reading with where it was taken, so a survey can be put on a map. It is used while the app is open, to show where you are on the map, and while a recording is running with the screen locked or another app in front (Android shows a notification the whole time, an iPhone its blue location indicator). | Saved in your survey files on your phone. Nowhere else. |
| **Your local Wi-Fi network** (optional, off by default) | Only if you turn on "USB bridge via PC" in Settings, to receive readings from a sensor plugged into your own computer. | Between your phone and your own computer. Nothing goes to the internet. |
| **The internet, for map images** | The app shows where you are and your route over satellite imagery, on its first screen, when you open a survey and when you open Map. The app downloads the picture tiles for the area on screen from Esri's World Imagery service. | Esri receives the standard details of any web request: your IP address and which map squares were asked for, which shows roughly where you are looking. No readings, survey files or account details are sent. Esri's privacy policy is at https://www.esri.com/en-us/privacy/overview |
| **The internet, for the public map** | Only if you open Map in the app. It downloads an outline of all the project's public surveys, and keeps a copy on your phone for when you have no signal. As you zoom in it downloads the detail for the area on screen, and when you open a survey, that survey's readings. | The project's website, hosted by Amazon, receives the standard details of any web request, such as your IP address, and which map squares and surveys were asked for, which shows roughly where you are looking. No reading, position, account or sensor details are sent. |
| **The internet, to check the connection** | To show whether the survey service can be reached. It asks when you open the app or tap Test again and, while you are signed in, about once a minute with the app open. | The project's service, hosted by Amazon, receives the standard details of any web request, such as your IP address. No reading, position, account or sensor details are sent. |
| **Storage on your phone** | To save your surveys as CSV files, and to remember your settings and sensor calibration. | Stays on your phone. |

## With an account (optional)

You can create an account in Settings to upload surveys to the project's
survey map. Nothing in this section happens unless you do.

### What is collected

| What | Why |
|---|---|
| **Your email address, and a password if you choose to have one** | To create the account, to send you the codes that confirm the address and sign you in, and to sign you in. Sign-in is handled by Amazon's sign-in service (Amazon Cognito). |
| **Your surveys** | Each uploaded reading holds the time on your phone, the GPS time, position, altitude and accuracy of the fix, the sensor's values and the approximate gas concentration worked out from them. Each survey also holds its start and end times, the sensor's identifier, the app version, and whether you chose public or private. |
| **Standard web request details** | Amazon, which hosts the service, receives your IP address whenever the app or the map website contacts it, as with any web request. |

While you are signed in with uploading on, your recordings are uploaded. If you
have not hidden your home, nothing of a survey is sent until you have answered
whether it passed your home. If you have, it is uploaded in parts as you go, and
the rest when you stop. A survey recorded earlier is uploaded only if you ask
for it.

### Hiding your home

A survey that starts or ends at home shows where you live. Until you have
hidden your home, the app asks about each survey before it is uploaded, and can
hide its start or its end. Or stand at home and turn on "Hide my home" in
Settings. The app then keeps an area around it, off-centre and irregular in shape, on your phone
only. Any reading taken inside that area is uploaded with no position, so the
project never receives it. The area itself is never uploaded.

The area then applies to every later upload. If you answer that a survey did not
pass your home, its positions are uploaded as they are.

### Who can see an uploaded survey

- **The project team sees and uses every uploaded survey, public or private,
  for methane research.** The app says so where you create the account and
  where you choose public or private.
- **Private** (the default): besides the project team, only you see it on the
  map.
- **Public**: you are offering it to the shared map, where other signed-in
  people can see its route, times and readings. Surveys from a new account are
  checked by the project before they appear to anyone else. Your email address
  is not shown to other users; a public survey carries the sensor's identifier
  and a random account number, which is the same on all of your surveys.
- **A public survey is also shown on the public map**, which anyone can see
  without signing in. That map shows each public survey's route, its sensor
  readings along it with the temperature, humidity, airflow and speed, the
  wind, the day it was made, and the places where readings were high. It
  carries no account or sensor identifier and does not give the time of day,
  though someone could narrow that down by comparing the weather shown with
  weather records. The same information can be downloaded from it as files.
  Because the route follows the roads you took, someone who knows you made a
  public survey on a given day could work out which one is yours. Positions
  inside your hidden home area are not in it.
- The project can withhold a public survey from the shared map and the public
  map, for example if its readings look wrong. You still see it.

You can crop a survey on the map website: cut off its start, its end or both.
The part cut off is then left out of the map, for you and for everyone else,
and out of the public map. Cropping hides that part; it does not delete it.
The survey as you uploaded it is kept, the project team can still use all of
it, and you can widen the crop or take it off later. As with making a survey
private, someone who had it open may be able to fetch the uncropped version
for a few more minutes, and a copy somebody already downloaded is not
recalled.

You can change a survey between public and private on the map website. If you
make a survey private, someone who had it open may be able to fetch it for a
few more minutes.

### Where it is kept, and for how long

Accounts and uploaded surveys are held by Rebel Heat on Amazon Web Services,
in private, encrypted storage. Uploaded surveys are kept with no fixed end
date, because the research compares places over time. They are not sold, and
are not shared with advertisers.

### The wind at the time of a survey

To show which way the wind was blowing, the project looks up past wind for
each uploaded survey, public or private, from a weather service, Open-Meteo.
It is sent the approximate area, as a square about 10 km across, and the
dates. It is not sent your route, any exact position or time, your account or
anything that identifies you or your sensor. The request comes from the
project's servers, not from your phone. Positions inside your hidden home area
are not used. The wind is shown with the survey to anyone who can see it,
including on the public map, where it is rounded and given without the hour. Open-Meteo's terms and privacy policy
are at https://open-meteo.com/en/terms

### The map website

Without signing in, the map website shows the public map described above. It
sends nothing about you to the project beyond the standard details of any web
request, and which map squares and surveys were asked for, which shows roughly
where you are looking.

The map website signs you in with the same account and shows the surveys you
are allowed to see. It keeps your sign-in in your browser's storage. It loads
its satellite imagery from Esri, which receives your IP address and which map
squares were asked for, as described above. It has no advertising, analytics
or tracking.

## What the app does not do

- It has no advertising, analytics or tracking of any kind.
- It does not sell your data.
- Without an account, it does not connect to the internet for anything except
  the map images, the public map and checking whether the survey service can be reached.
- It does not use your location when you are not recording or looking at the
  app.

## Sharing your surveys yourself

You can choose to share a survey file, for example by email or to a cloud
drive, using your phone's normal share menu. A survey file contains the gas
readings with their times and GPS positions, including any taken at home: the
hidden-home area applies to uploads, not to the files on your phone. Once you
share a file, the app or service you send it to handles it under its own
privacy policy.

## Deleting your data

**On your phone.** You can delete any survey from the Surveys screen in the
app. Uninstalling the app deletes all of its surveys, settings and calibration
from your phone.

**Uploaded surveys and your account.** Deleting a survey from your phone, or
uninstalling the app, does not delete what you have already uploaded.

To delete your account, sign in and tap "Delete account": in the app, under
"Phone to cloud", or on the map website, under "Account". This deletes your
account, your email address and every survey you have set to private. It cannot
be undone. You are signed out at once, and the surveys are normally gone within
minutes; anything another phone was still sending is dealt with within two
hours. Surveys saved on your phone stay there until you delete them.

**Surveys you made public are kept.** They are taken off the shared map and the
public map, so other people no longer see them, but the project keeps them for
its methane research, which compares the same places over time. It relies on its
legitimate interest in that research. They are kept under a random account
number, without your email address, and include the route, readings and times.
If you had cropped one, the part you cut off is deleted. You can object, and ask
for them to be deleted, using the contact below. Say so before you delete your
account if you can: afterwards there is no email address to find them by.

Two more things are outside this. If the project ever withheld one of your surveys
from the map, its record of that decision is kept: it has the survey's name,
which is usually the date and time it started, a random account number and a
note of the reason, but not your email address or any position. And a copy that
somebody already downloaded from the public map is not recalled.

The app cannot yet delete a single uploaded survey. You can ask for that, or
for a copy of what is held about you, using the contact below.

## Children

The app is not aimed at children. Do not create an account if you are under
16.

## Changes

If this policy changes, the new version will be posted at this same address
with a new date at the top.

## Contact

Questions about this policy can be raised at
https://github.com/JamesTwallin/gas_sensor/issues. That page is public: do not
post your email address or a survey there. Say that you have a request about
your data and you will be contacted privately.
