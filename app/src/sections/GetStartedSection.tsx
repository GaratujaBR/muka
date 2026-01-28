import { useEffect, useRef } from 'react';
import gsap from 'gsap';
import { ScrollTrigger } from 'gsap/ScrollTrigger';
import { Upload, FileText } from 'lucide-react';

gsap.registerPlugin(ScrollTrigger);

export default function GetStartedSection() {
  const sectionRef = useRef<HTMLElement>(null);
  const ctaRef = useRef<HTMLDivElement>(null);
  const footerRef = useRef<HTMLElement>(null);

  useEffect(() => {
    const section = sectionRef.current;
    const cta = ctaRef.current;
    const footer = footerRef.current;

    if (!section || !cta || !footer) return;

    const ctx = gsap.context(() => {
      // CTA animation
      gsap.fromTo(cta, 
        { y: '8vh', opacity: 0 }, 
        { 
          y: 0, 
          opacity: 1, 
          duration: 0.8,
          ease: 'power2.out',
          scrollTrigger: {
            trigger: cta,
            start: 'top 85%',
            end: 'top 50%',
            scrub: 0.5
          }
        }
      );

      // Footer animation
      gsap.fromTo(footer, 
        { opacity: 0 }, 
        { 
          opacity: 1, 
          duration: 0.6,
          ease: 'power2.out',
          scrollTrigger: {
            trigger: footer,
            start: 'top 90%',
            end: 'top 70%',
            scrub: 0.5
          }
        }
      );

    }, section);

    return () => ctx.revert();
  }, []);

  return (
    <section ref={sectionRef} className="relative bg-[#05060B]">
      {/* CTA Area with Background */}
      <div className="relative min-h-[60vh] flex items-center justify-center">
        {/* Background Image */}
        <div className="absolute inset-0">
          <img 
            src="/closing_road.jpg" 
            alt="Night road" 
            className="w-full h-full object-cover"
          />
          <div className="absolute inset-0 gradient-overlay-top" />
        </div>

        {/* CTA Content */}
        <div 
          ref={ctaRef}
          className="relative z-10 text-center px-6 py-[16vh]"
        >
          <h2 className="text-[clamp(34px,4vw,56px)] font-extrabold text-[#F4F6FF] mb-4">
            Ready to write from voice?
          </h2>
          <p className="text-lg text-[#A7B0C8] mb-8 max-w-[400px] mx-auto">
            Upload a take. Keep your melody. Get lyrics that fit.
          </p>
          
          <div className="flex flex-col sm:flex-row items-center justify-center gap-4">
            <button className="btn-primary flex items-center gap-2">
              <Upload className="w-4 h-4" />
              Upload audio
            </button>
            <button className="btn-outline flex items-center gap-2">
              <FileText className="w-4 h-4" />
              View documentation
            </button>
          </div>
        </div>
      </div>

      {/* Footer */}
      <footer 
        ref={footerRef}
        className="relative bg-[#05060B] border-t border-[#F4F6FF]/10 py-[6vh] px-[6vw]"
      >
        <div className="max-w-[1100px] mx-auto">
          <div className="flex flex-col md:flex-row justify-between items-start md:items-center gap-8">
            {/* Logo */}
            <div>
              <span className="text-xl font-bold text-[#F4F6FF]">Vocalytics</span>
              <p className="text-sm text-[#A7B0C8] mt-1">
                Vocal-to-lyrics system
              </p>
            </div>

            {/* Links */}
            <div className="flex flex-wrap gap-8 md:gap-12">
              <div>
                <h4 className="font-mono text-xs uppercase tracking-wider text-[#A7B0C8] mb-3">
                  Product
                </h4>
                <ul className="space-y-2">
                  <li><a href="#" className="text-sm text-[#F4F6FF] hover:text-[#B6FF2E] transition-colors">Features</a></li>
                  <li><a href="#" className="text-sm text-[#F4F6FF] hover:text-[#B6FF2E] transition-colors">Pricing</a></li>
                  <li><a href="#" className="text-sm text-[#F4F6FF] hover:text-[#B6FF2E] transition-colors">Changelog</a></li>
                </ul>
              </div>
              <div>
                <h4 className="font-mono text-xs uppercase tracking-wider text-[#A7B0C8] mb-3">
                  Company
                </h4>
                <ul className="space-y-2">
                  <li><a href="#" className="text-sm text-[#F4F6FF] hover:text-[#B6FF2E] transition-colors">About</a></li>
                  <li><a href="#" className="text-sm text-[#F4F6FF] hover:text-[#B6FF2E] transition-colors">Contact</a></li>
                </ul>
              </div>
              <div>
                <h4 className="font-mono text-xs uppercase tracking-wider text-[#A7B0C8] mb-3">
                  Legal
                </h4>
                <ul className="space-y-2">
                  <li><a href="#" className="text-sm text-[#F4F6FF] hover:text-[#B6FF2E] transition-colors">Privacy</a></li>
                  <li><a href="#" className="text-sm text-[#F4F6FF] hover:text-[#B6FF2E] transition-colors">Terms</a></li>
                </ul>
              </div>
            </div>
          </div>

          {/* Copyright */}
          <div className="mt-12 pt-6 border-t border-[#F4F6FF]/5">
            <p className="text-xs text-[#A7B0C8]/60 text-center">
              © 2026 Vocalytics. All rights reserved.
            </p>
          </div>
        </div>
      </footer>
    </section>
  );
}
