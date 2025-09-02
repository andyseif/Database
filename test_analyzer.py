#!/usr/bin/env python3
"""
Test script for the Fortran Code Analyzer
"""

import re
import sys

class FortranAnalyzer:
    def __init__(self):
        self.suggestions = []
        self.warnings = []
        self.improvements = []
    
    def analyze_code(self, code):
        """Main analysis function"""
        self.suggestions = []
        self.warnings = []
        self.improvements = []
        
        lines = code.split('\n')
        
        # Perform various checks
        self.check_implicit_none(lines)
        self.check_variable_declarations(lines)
        self.check_deprecated_features(lines)
        self.check_formatting(lines)
        self.check_modern_features(lines)
        
        return self.generate_report()
    
    def check_implicit_none(self, lines):
        """Check if implicit none is used"""
        has_implicit_none = False
        program_found = False
        
        for line in lines:
            line_clean = line.strip().lower()
            if line_clean.startswith('program') or line_clean.startswith('subroutine') or line_clean.startswith('function'):
                program_found = True
            if 'implicit none' in line_clean:
                has_implicit_none = True
        
        if program_found and not has_implicit_none:
            self.warnings.append({
                'type': 'Missing implicit none',
                'description': 'Consider adding "implicit none" to prevent implicit variable typing',
                'suggestion': 'Add "implicit none" after program/subroutine/function declaration'
            })
    
    def check_variable_declarations(self, lines):
        """Check for old-style variable declarations"""
        old_style_patterns = [
            r'\binteger\s+\w+\s*,\s*\w+',  # integer i, j
            r'\breal\s+\w+\s*,\s*\w+',     # real x, y
            r'\bdouble\s+precision',       # double precision
            r'\breal\*8',                  # real*8
            r'\binteger\*4'                # integer*4
        ]
        
        for i, line in enumerate(lines):
            line_clean = line.strip().lower()
            for pattern in old_style_patterns:
                if re.search(pattern, line_clean):
                    if 'double precision' in line_clean:
                        self.improvements.append({
                            'type': 'Modernize declarations',
                            'line': i + 1,
                            'description': 'Consider using modern Fortran real declarations',
                            'suggestion': 'Use "real(real64)" instead of "double precision" (requires "use iso_fortran_env")'
                        })
                    elif 'real*8' in line_clean or 'integer*4' in line_clean:
                        self.improvements.append({
                            'type': 'Modernize declarations',
                            'line': i + 1,
                            'description': 'Avoid non-standard kind specifications',
                            'suggestion': 'Use parameterized derived types like "real(real64)" or "integer(int32)"'
                        })
    
    def check_deprecated_features(self, lines):
        """Check for deprecated Fortran features"""
        deprecated_patterns = [
            (r'\bgoto\s+\d+', 'GOTO statements', 'Use structured programming with if-then-else, do loops, or select case'),
            (r'\bcommon\s*/', 'COMMON blocks', 'Use modules for shared data'),
            (r'\bequivalence\s*\(', 'EQUIVALENCE statements', 'Use derived types or pointers'),
            (r'\bentry\s+\w+', 'ENTRY statements', 'Use separate procedures'),
            (r'\bdata\s+\w+/', 'DATA statements in executable section', 'Initialize variables in declarations or use parameter')
        ]
        
        for i, line in enumerate(lines):
            line_clean = line.strip().lower()
            for pattern, feature, suggestion in deprecated_patterns:
                if re.search(pattern, line_clean):
                    self.warnings.append({
                        'type': f'Deprecated feature: {feature}',
                        'line': i + 1,
                        'description': f'Found deprecated {feature.lower()}',
                        'suggestion': suggestion
                    })
    
    def check_formatting(self, lines):
        """Check code formatting and style"""
        for i, line in enumerate(lines):
            # Check for very long lines
            if len(line) > 132:
                self.improvements.append({
                    'type': 'Line length',
                    'line': i + 1,
                    'description': 'Line exceeds 132 characters',
                    'suggestion': 'Consider breaking long lines using continuation (&)'
                })
    
    def check_modern_features(self, lines):
        """Suggest modern Fortran features"""
        code_text = '\n'.join(lines).lower()
        
        # Check if using modules
        if 'subroutine' in code_text or 'function' in code_text:
            if 'module' not in code_text:
                self.suggestions.append({
                    'type': 'Use modules',
                    'description': 'Consider organizing procedures in modules',
                    'suggestion': 'Modules provide better organization, explicit interfaces, and namespace control'
                })
        
        # Check for intent declarations
        if ('subroutine' in code_text or 'function' in code_text) and 'intent' not in code_text:
            self.suggestions.append({
                'type': 'Intent declarations',
                'description': 'Consider adding intent declarations to procedure arguments',
                'suggestion': 'Use intent(in), intent(out), or intent(inout) for better documentation and optimization'
            })
    
    def generate_report(self):
        """Generate text report of analysis results"""
        report = []
        
        # Summary
        total_issues = len(self.warnings) + len(self.improvements) + len(self.suggestions)
        report.append(f"Analysis Summary")
        report.append(f"Found {total_issues} potential improvements:")
        report.append(f"- {len(self.warnings)} warnings")
        report.append(f"- {len(self.improvements)} improvements") 
        report.append(f"- {len(self.suggestions)} suggestions")
        report.append("")
        
        # Warnings (Critical issues)
        if self.warnings:
            report.append("⚠️ WARNINGS")
            for warning in self.warnings:
                report.append(f"• {warning['type']}")
                if 'line' in warning:
                    report.append(f"  Line {warning['line']}")
                report.append(f"  {warning['description']}")
                report.append(f"  Suggestion: {warning['suggestion']}")
                report.append("")
        
        # Improvements
        if self.improvements:
            report.append("🔧 IMPROVEMENTS")
            for improvement in self.improvements:
                report.append(f"• {improvement['type']}")
                if 'line' in improvement:
                    report.append(f"  Line {improvement['line']}")
                report.append(f"  {improvement['description']}")
                report.append(f"  Suggestion: {improvement['suggestion']}")
                report.append("")
        
        # Suggestions
        if self.suggestions:
            report.append("💡 SUGGESTIONS")
            for suggestion in self.suggestions:
                report.append(f"• {suggestion['type']}")
                report.append(f"  {suggestion['description']}")
                report.append(f"  Suggestion: {suggestion['suggestion']}")
                report.append("")
        
        if total_issues == 0:
            report.append("✅ Great!")
            report.append("No obvious issues found. Your code follows good Fortran practices!")
        
        return '\n'.join(report)


def main():
    # Test with sample Fortran code
    sample_code = '''
PROGRAM example
    real*8 x, y, z
    integer i, j
    common /shared/ a, b
    
    x = 1.0
    y = 2.0
    
    do i = 1, 10
        z = x + y
    end do
    
    if (z .gt. 5.0) goto 100
    
    print *, z
    
100 continue
    print *, "Done"
    
END PROGRAM
'''

    print("Testing Fortran Code Analyzer")
    print("=" * 50)
    print("Sample code:")
    print(sample_code)
    print("=" * 50)
    
    analyzer = FortranAnalyzer()
    report = analyzer.analyze_code(sample_code)
    print("Analysis Results:")
    print(report)
    
    # Test with modern code
    modern_code = '''
module example_mod
    use iso_fortran_env, only: real64
    implicit none
    
contains
    
    subroutine calculate(x, y, result)
        real(real64), intent(in) :: x, y
        real(real64), intent(out) :: result
        
        result = x + y
    end subroutine calculate
    
end module example_mod

program modern_example
    use example_mod
    use iso_fortran_env, only: real64
    implicit none
    
    real(real64) :: x, y, result
    
    x = 1.0_real64
    y = 2.0_real64
    
    call calculate(x, y, result)
    print *, "Result:", result
    
end program modern_example
'''

    print("\n" + "=" * 50)
    print("Testing with modern Fortran code:")
    print(modern_code)
    print("=" * 50)
    
    report2 = analyzer.analyze_code(modern_code)
    print("Analysis Results:")
    print(report2)

if __name__ == "__main__":
    main()