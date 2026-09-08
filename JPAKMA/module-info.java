/**
 * Java Platform Module System (JPMS)
 */
open module jpakma {
    requires java.desktop;
    requires java.xml;
    requires com.fazecast.jSerialComm;
    requires batik.all;
    
    exports de.uniwuerzburg.physik.pakma;
    exports de.uniwuerzburg.physik.pakma.gui;
    exports de.uniwuerzburg.physik.pakma.model;
    exports de.uniwuerzburg.physik.pakma.measle;
    exports de.uniwuerzburg.physik.pakma.pme;
    exports de.uniwuerzburg.physik.pakma.svg;
    exports de.uniwuerzburg.physik.pakma.util;
}
