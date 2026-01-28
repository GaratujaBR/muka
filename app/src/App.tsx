import { useEffect } from 'react';
import gsap from 'gsap';
import { ScrollTrigger } from 'gsap/ScrollTrigger';
import Navigation from './components/Navigation';
import HeroSection from './sections/HeroSection';
import ProcessingSection from './sections/ProcessingSection';
import LyricsRevealSection from './sections/LyricsRevealSection';
import HowItWorksSection from './sections/HowItWorksSection';
import GetStartedSection from './sections/GetStartedSection';

gsap.registerPlugin(ScrollTrigger);

function App() {
  useEffect(() => {
    // Wait for all ScrollTriggers to be created
    const timer = setTimeout(() => {
      const pinned = ScrollTrigger.getAll()
        .filter(st => st.vars.pin)
        .sort((a, b) => a.start - b.start);
      
      const maxScroll = ScrollTrigger.maxScroll(window);
      
      if (!maxScroll || pinned.length === 0) return;

      // Build pinned ranges with settle ratios
      const pinnedRanges = pinned.map(st => {
        const start = st.start / maxScroll;
        const end = (st.end ?? st.start) / maxScroll;
        // settleRatio: 0.5 for most sections, 0.52 for lyrics reveal
        const settleRatio = 0.5;
        const center = start + (end - start) * settleRatio;
        return { start, end, center };
      });

      // Global snap configuration
      ScrollTrigger.create({
        snap: {
          snapTo: (value: number) => {
            // Check if within any pinned range (with small buffer)
            const inPinned = pinnedRanges.some(
              r => value >= r.start - 0.02 && value <= r.end + 0.02
            );
            
            if (!inPinned) return value; // Flowing section: free scroll

            // Find nearest pinned center
            const target = pinnedRanges.reduce((closest, r) =>
              Math.abs(r.center - value) < Math.abs(closest - value) ? r.center : closest,
              pinnedRanges[0]?.center ?? 0
            );
            
            return target;
          },
          duration: { min: 0.15, max: 0.35 },
          delay: 0,
          ease: 'power2.out'
        }
      });
    }, 500);

    return () => {
      clearTimeout(timer);
      ScrollTrigger.getAll().forEach(st => st.kill());
    };
  }, []);

  return (
    <div className="relative bg-[#05060B] min-h-screen">
      {/* Grain Overlay */}
      <div className="grain-overlay" />
      
      {/* Navigation */}
      <Navigation />
      
      {/* Main Content */}
      <main className="relative">
        {/* Section 1: Hero - z-10 */}
        <HeroSection />
        
        {/* Section 2: Processing - z-20 */}
        <ProcessingSection />
        
        {/* Section 3: Lyrics Reveal - z-30 */}
        <LyricsRevealSection />
        
        {/* Section 4: How It Works - flowing */}
        <div id="how-it-works">
          <HowItWorksSection />
        </div>
        
        {/* Section 5: Get Started - flowing */}
        <div id="get-started">
          <GetStartedSection />
        </div>
      </main>
    </div>
  );
}

export default App;
