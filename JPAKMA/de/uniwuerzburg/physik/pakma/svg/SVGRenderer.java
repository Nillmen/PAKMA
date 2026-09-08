//
//  SVGRenderer.java
//  jpakma
//
//  Created by Stefan Schoenberger on Tue Dec 17 2002.
//  Copyright (c) 2002 Uni Wuerzburg. All rights reserved.
//

package de.uniwuerzburg.physik.pakma.svg;

import java.io.*;
import java.awt.Graphics2D;
import org.apache.batik.svggen.SVGGraphics2D;
import org.apache.batik.dom.GenericDOMImplementation;
import org.w3c.dom.Document;
import org.w3c.dom.DOMImplementation;

public class SVGRenderer {
    protected DOMImplementation domImpl;
    protected Document document;
    protected SVGGraphics2D svgGenerator = null;
    
    public SVGRenderer() {
        try {
            // Get a DOMImplementation
            domImpl = GenericDOMImplementation.getDOMImplementation();

            // Create an instance of org.w3c.dom.Document
            document = domImpl.createDocument( null, "svg", null );
        } catch ( Exception e ) {
            domImpl = null;
            document = null;
        }
    }

    public Graphics2D getGraphicsContext() {
        if ( svgGenerator==null )
            // Create an instance of the SVG Generator
            svgGenerator = new SVGGraphics2D( document );
        return svgGenerator;
    }

    public void stream( OutputStream os ) throws Exception {
        if ( svgGenerator==null )
            return;
        // Finally, stream out SVG to the standard output using UTF-8
        // character to byte encoding
        boolean useCSS = true; // we want to use CSS style attribute
        Writer out = new OutputStreamWriter( os, "UTF-8" );
        svgGenerator.stream( out, useCSS );
        out.close();
    }
}
