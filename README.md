
# SolarSense

**Developer:** Nika Gusev  
**Course:** CISC 106 – University of Delaware  
**Semester:** Fall 2026  

## Project Overview

SolarSense is a website designed to help households estimate how much electricity solar panels can generate and understand how renewable energy could reduce their dependence on the electrical grid.

The website was developed using Python and the Drafter library.

## Website and Demonstration

- [Deployed SolarSense Website]([INSERT_WEBSITE_URL](https://nikagusev.github.io/SolarSense/?route=index))
- [Project Demonstration Video]([INSERT_VIDEO_URL](https://drive.google.com/file/d/14VyF1DeEMlUq5hcsQKJdSEYmNxBIWkBL/view?usp=sharing))

## Website Features

- Calculate estimated daily solar energy production.
- Determine the percentage of household electricity needs potentially covered by solar energy.
- Estimate monthly and annual solar energy production.
- Visualize solar energy coverage using a progress bar.
- Save, compare, rename, and delete solar system calculations.
- Learn about solar energy, calculator inputs, and the equations used.
- Experiment with a sample calculation before entering personal values.

## How to Use SolarSense

1. Visit the Learn page to understand the calculator inputs.
2. Navigate to the Calculator page.
3. Enter a system name, solar panel area, peak sunlight hours, panel efficiency, system losses, and daily household electricity usage.
4. Click Calculate to view the results.
5. Save the calculation to compare it with other solar configurations on the My Systems page.

## User Testing and Improvements

Following user testing, I made several improvements to the website:

- Updated the home page to better guide first-time users.
- Expanded the Learn page to define variables and explain calculations.
- Added a worked example to demonstrate the calculator.
- Improved input descriptions, particularly the System Name input.
- Added the ability to rename saved calculations.
- Updated the visual design for a cleaner and more modern appearance.
- Preserved the simple navigation and functionality that the user enjoyed.

## Technical Implementation

The project includes:

- 11 Drafter routes
- 6 distinct pages
- 2 dataclasses: SolarSystem and State
- 6 state fields
- A list of SolarSystem instances
- 7 input fields across the website
- Conditional statements for input validation and calculations
- A loop for displaying saved solar systems
- Helper functions and Bakery unit tests
- Type annotations and docstrings

## Project Documentation

This repository contains the planning worksheets, user testing feedback, final project update worksheet, and AI conversations associated with the development of SolarSense.

## Limitations

SolarSense provides educational estimates rather than professional solar installation forecasts. Actual electricity generation and grid dependence may vary depending on weather conditions, panel orientation, energy storage, and household electricity consumption patterns.
