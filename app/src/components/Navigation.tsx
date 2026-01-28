import { useEffect, useState } from 'react';
import { Upload, Menu, X } from 'lucide-react';

export default function Navigation() {
  const [isScrolled, setIsScrolled] = useState(false);
  const [isMobileMenuOpen, setIsMobileMenuOpen] = useState(false);

  useEffect(() => {
    const handleScroll = () => {
      setIsScrolled(window.scrollY > 100);
    };

    window.addEventListener('scroll', handleScroll, { passive: true });
    return () => window.removeEventListener('scroll', handleScroll);
  }, []);

  const scrollToSection = (id: string) => {
    const element = document.getElementById(id);
    if (element) {
      element.scrollIntoView({ behavior: 'smooth' });
    }
    setIsMobileMenuOpen(false);
  };

  return (
    <>
      <nav 
        className={`fixed top-0 left-0 right-0 z-50 transition-all duration-500 ${
          isScrolled 
            ? 'bg-[#05060B]/90 backdrop-blur-md border-b border-[#F4F6FF]/5' 
            : 'bg-transparent'
        }`}
      >
        <div className="flex items-center justify-between px-[6vw] py-4">
          {/* Logo */}
          <a 
            href="#" 
            onClick={(e) => { e.preventDefault(); window.scrollTo({ top: 0, behavior: 'smooth' }); }}
            className="text-xl font-bold text-[#F4F6FF] hover:text-[#B6FF2E] transition-colors"
          >
            Vocalytics
          </a>

          {/* Desktop Nav */}
          <div className="hidden md:flex items-center gap-8">
            <button 
              onClick={() => scrollToSection('how-it-works')}
              className="text-sm text-[#A7B0C8] hover:text-[#F4F6FF] transition-colors"
            >
              How it works
            </button>
            <button 
              onClick={() => scrollToSection('get-started')}
              className="text-sm text-[#A7B0C8] hover:text-[#F4F6FF] transition-colors"
            >
              Try it
            </button>
            <button 
              onClick={() => scrollToSection('get-started')}
              className="text-sm text-[#A7B0C8] hover:text-[#F4F6FF] transition-colors"
            >
              Docs
            </button>
            <button className="btn-outline flex items-center gap-2 py-2 px-4 text-xs">
              <Upload className="w-3 h-3" />
              Upload audio
            </button>
          </div>

          {/* Mobile Menu Button */}
          <button 
            onClick={() => setIsMobileMenuOpen(!isMobileMenuOpen)}
            className="md:hidden p-2 text-[#F4F6FF]"
          >
            {isMobileMenuOpen ? <X className="w-5 h-5" /> : <Menu className="w-5 h-5" />}
          </button>
        </div>
      </nav>

      {/* Mobile Menu */}
      <div 
        className={`fixed inset-0 z-40 bg-[#05060B]/98 backdrop-blur-lg transition-all duration-300 md:hidden ${
          isMobileMenuOpen ? 'opacity-100 pointer-events-auto' : 'opacity-0 pointer-events-none'
        }`}
      >
        <div className="flex flex-col items-center justify-center h-full gap-8">
          <button 
            onClick={() => scrollToSection('how-it-works')}
            className="text-2xl font-bold text-[#F4F6FF] hover:text-[#B6FF2E] transition-colors"
          >
            How it works
          </button>
          <button 
            onClick={() => scrollToSection('get-started')}
            className="text-2xl font-bold text-[#F4F6FF] hover:text-[#B6FF2E] transition-colors"
          >
            Try it
          </button>
          <button 
            onClick={() => scrollToSection('get-started')}
            className="text-2xl font-bold text-[#F4F6FF] hover:text-[#B6FF2E] transition-colors"
          >
            Docs
          </button>
          <button className="btn-primary flex items-center gap-2 mt-4">
            <Upload className="w-4 h-4" />
            Upload audio
          </button>
        </div>
      </div>
    </>
  );
}
