Redesign and implement the UI/UX of my existing Cornell student travel itinerary website. The existing content is good, but the interface currently requires excessive vertical scrolling and does not feel intuitive to navigate.

Please inspect the existing codebase, understand the current functionality, and implement the redesign directly. Preserve existing content, functionality, APIs, database connections, and business logic.

DESIGN REFERENCES

Use Apple Maps as the primary UI/UX reference:
https://maps.apple.com/frame?center=42.433344%2C-76.499342&span=0.032431%2C0.065607

Take additional inspiration from Airbnb's map search and Google Travel's itinerary management.

Keep everything in LIGHT MODE. The final website should feel modern, minimal, polished, intuitive, and specifically designed for Cornell students.

1. OVERALL LAYOUT

- Convert the website into a single-screen, full-viewport application (100dvh).
- Eliminate page-level vertical scrolling on desktop.
- Implement a split-screen layout with approximately 45% dedicated to destination discovery and itinerary planning on the left and 55% dedicated to an interactive map on the right.
- Keep the map visible throughout the entire planning experience.
- Make the left panel independently scrollable.
- Allow users to collapse, expand, and resize the left panel.
- Keep search and navigation controls accessible.
- Remove oversized hero sections, unnecessary banners, excessive whitespace, and redundant headings.
- Avoid placing important functionality below the fold.

2. LEFT PANEL — NAVIGATION

Organize the existing functionality into three primary tabs:

- Explore
- My Itinerary
- Saved

Use a compact segmented navigation control with smooth transitions between tabs. Switching tabs should preserve the user's selections, filters, and map position.

3. EXPLORE TAB

Include:

- A prominent search bar with autocomplete.
- A customizable starting location, defaulting to Cornell University.
- Compact horizontal filter chips.
- A More Filters button for additional preferences.
- A scrollable list of recommended destinations.
- Sorting by distance, affordability, travel time, and relevance where supported.

Include student-oriented filters:

- Budget
- Available time
- Transportation
- Distance
- Activity type
- Group size
- Indoor/outdoor
- Student discounts
- No car needed

Include quick discovery suggestions such as:

- Between Classes
- Under $20
- No Car Needed
- Weekend Getaway
- Date Ideas
- Parents Visiting
- Rainy Day
- Free Activities
- Hidden Gems

Keep these suggestions compact so they do not overwhelm the interface.

4. DESTINATION CARDS

Redesign destination cards into compact, horizontal cards that efficiently use available space.

Each card should include, where data is available:

- Destination thumbnail
- Destination name
- Category
- Estimated travel time from campus
- Estimated cost per person
- Transportation options
- Recommended visit duration
- Bookmark icon
- Add to Trip button

Avoid excessively large images and unnecessary descriptions.

Clicking a card should transition to a destination details view within the same left panel, with a back button that restores the previous search results and scroll position.

5. INTERACTIVE MAP

The map should visually resemble Apple Maps in light mode.

- Default to Cornell University and Ithaca.
- Use a clean, muted map style.
- Display category-specific destination markers.
- Highlight corresponding markers when hovering over destination cards.
- Highlight corresponding cards when selecting map markers.
- Display a compact destination preview when a marker is selected.
- Automatically adjust map bounds when building an itinerary.
- Display numbered itinerary stops and connecting routes.
- Include floating zoom, recenter, fullscreen, and map-style controls.
- Include a Search This Area button when the user moves the map.
- Cluster overlapping markers when zoomed out.
- Preserve map position when switching between tabs.

Ensure the map is fully functional and synchronized with the left panel.

6. MY ITINERARY TAB

Create an interactive itinerary builder within the left panel.

Include:

- Editable trip name
- Date and departure time
- Starting location
- Transportation method
- Number of travelers
- Budget per person
- Timeline-based itinerary
- Drag-and-drop destination reordering
- Editable arrival and departure times
- Travel time between destinations
- Add and remove destination controls
- Multi-day itinerary support where applicable

Display a sticky summary at the bottom of the panel showing:

- Total estimated cost per person
- Total travel time
- Total trip duration
- Number of destinations
- Remaining budget

Include Save Trip, Share Trip, and Optimize Route actions where supported.

Changes to the itinerary should immediately update the map, route, and trip summary.

7. CORNELL-SPECIFIC EXPERIENCE

Make the application feel intentionally designed for Cornell students.

Include starting location options such as:

- North Campus
- West Campus
- Central Campus
- Collegetown

Prioritize:

- TCAT accessibility
- Walking and biking
- Car-free destinations
- Student-friendly budgets
- Short trips between classes
- Weekend trips from Ithaca
- Seasonal activities
- Group cost splitting
- Student discounts

Do not fabricate travel times, transportation schedules, prices, ratings, or discounts. Use existing verified data and clearly label estimates or unavailable information.

8. VISUAL DESIGN SYSTEM

- Maintain the existing brand identity where appropriate.
- Use a white and soft off-white background.
- Use Cornell red (#B31B1B) sparingly as an accent color.
- Use dark charcoal text with muted secondary text.
- Use Inter, SF Pro, or a similar clean sans-serif font.
- Use consistent 8px spacing increments.
- Use subtle 1px borders and minimal shadows.
- Use 12–16px corner radiuses.
- Use consistent outline icons from a single icon library.
- Use subtle 150–250ms transitions.
- Maintain clear visual hierarchy and accessible contrast.
- Avoid excessive gradients, decorative blobs, oversized typography, unnecessary emojis, and excessive card nesting.
- Avoid making the website look like a generic AI-generated dashboard or landing page.

9. MOBILE RESPONSIVENESS

On mobile, use an Apple Maps-style interface:

- Full-screen interactive map.
- Draggable bottom sheet with collapsed, half-expanded, and fully expanded states.
- Accessible search and filtering.
- Touch-friendly buttons.
- Persistent navigation.
- Smooth transitions between destination discovery and itinerary planning.
- Preserve map position when opening and closing destination details.
- Respect mobile safe areas.

10. FINISHING TOUCHES

Implement polished UI states for:

- Loading skeletons
- Empty itineraries
- Empty saved destinations
- No search results
- API errors
- Successful bookmarking
- Adding and removing destinations
- Undo actions
- Hover, active, selected, and disabled states
- Keyboard navigation and visible focus indicators

11. IMPLEMENTATION AND VERIFICATION

Before making changes, inspect the current application structure and identify all existing features that must be preserved.

Implement the redesign directly within the existing codebase. Reuse existing components and dependencies whenever reasonable.

Do not introduce nonfunctional buttons, placeholder interactions, or mock data. If a proposed feature requires an unavailable API or backend integration, clearly identify that limitation and prioritize completing the working UI.

After implementation:

- Run the application.
- Test all navigation and existing functionality.
- Verify map and destination synchronization.
- Test adding, removing, saving, and reordering destinations.
- Check responsive layouts at 1440px, 1280px, 1024px, 768px, and 390px.
- Check for unexpected scrolling, overlapping elements, clipped text, and broken layouts.
- Run existing lint, build, and test commands.
- Inspect the rendered application and iterate on visual issues before finishing.
- Provide before-and-after screenshots where possible.
- Summarize the changes and any remaining limitations.

The primary goal is to allow a Cornell student to discover a destination, evaluate affordability and accessibility, and build an itinerary without leaving the main screen.

Prioritize usability, information density, visual consistency, and a seamless map-based planning experience. Complete the implementation rather than only providing a design proposal.
