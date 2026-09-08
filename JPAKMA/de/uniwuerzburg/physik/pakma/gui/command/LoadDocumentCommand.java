package de.uniwuerzburg.physik.pakma.gui.command;

import java.util.zip.*;
import java.io.*;
import java.net.URL;
import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.util.*;
import de.uniwuerzburg.physik.pakma.model.*;

/**
 * Describe class <code>LoadDocumentCommand</code> here.
 *
 * @version $Revision: 1.16 $
 * @see UnrevertibleCommand
 **/

public class LoadDocumentCommand extends UnrevertibleCommand {
    private Document doc;
    private URL source;

    public LoadDocumentCommand( Document doc, String filename ) {
        this.doc = doc;
        this.source = null;

        if ( doc.getContext()==null ) {
            try {
                File file = new File( filename );
                if ( file.exists() && file.canRead() )
                    source = file.toURL();
            } catch ( Exception e1 ) {
                source = null;
            }
        }

        if ( source==null ) {
            try {
                if ( doc.getContext()!=null )
                    source = new URL( doc.getContext(), filename );
                else
                    source = new URL( filename );
            } catch ( Exception e2 ) {
                source = null;
                EventLog.out.put( EventLog.ERROR, this,
                                  "Not a file name or URL: '"+filename+"'" );
            }
        }
    }

    public LoadDocumentCommand( Document doc, File file ) {
        this.doc = doc;
        try {
            source = file.toURL();
        } catch( Exception e ) {
            source = null;
            EventLog.out.put( EventLog.ERROR, this,
                              "Unable to get URL from file '"+file+"'" );
        }
    }

    protected void doIt() {
        String error = loadDocument( true );
        if ( error!=null )
            error = loadDocument( false );
        if ( error!=null ) {
            EventLog.out.put( EventLog.ERROR, this,
                              "Unable to read file '"
                              +(source!=null?source.toString():"null")
                              +(error!=null?"', error: "+error:"'") );
        }
    }

    private String loadDocument( boolean compressed ) {
        URL context = doc.getContext();
        try {
            String encoding = "";
            InputStream fs;
            if ( compressed )
                fs = new GZIPInputStream( source.openStream() );
            else
                fs = source.openStream();
            doc.setContext( source );
            if ( !doc.read( fs, encoding = "UTF-8" ) ) {
                fs = new GZIPInputStream( source.openStream() );
                doc.read( fs, encoding = "ISO-8859-1" );
            }
            doc.clearModified();
            EventLog.out.put( EventLog.DEBUG, this,
                              "Document loaded (encoding: "+encoding+")" );
        } catch ( Exception ex ) {
            doc.setContext( context );
            String msg = ex.getMessage();
            return msg!=null?msg:"unknown";
        }
        return null;
    }        
    
    public String getDescription() {
        return "Document loaded";
    }
}
