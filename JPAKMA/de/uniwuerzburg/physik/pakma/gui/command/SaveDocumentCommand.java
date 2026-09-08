package de.uniwuerzburg.physik.pakma.gui.command;

import java.util.zip.*;
import java.io.*;
import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.util.*;
import de.uniwuerzburg.physik.pakma.model.*;

/**
 * Describe class <code>SaveDocumentCommand</code> here.
 *
 * @version $Revision: 1.9 $
 * @see UnrevertibleCommand
 **/

public class SaveDocumentCommand extends UnrevertibleCommand {
    private Document doc;
    private File file;

    public SaveDocumentCommand( Document doc, String filename ) {
        String ext = getExtension( filename );
        if ( ext==null || !ext.toLowerCase().equals( "pap" ) )
            filename = filename+".pap";
        this.doc = doc;
        this.file = new File( filename );
    }

    public SaveDocumentCommand( Document doc, File file ) {
        this.doc = doc;
        this.file = file;
    }

    protected void doIt() {
        try {
            OutputStream fs = new GZIPOutputStream(
                                     new FileOutputStream( file ) );
            doc.setContext( file.toURL() );
            doc.write( fs, "UTF-8" );
            try {
                fs.close();
                doc.clearModified();
                EventLog.out.put( EventLog.DEBUG, this,
                                  "Document saved" );
            } catch( Exception ex ) {
            }
        } catch ( Exception ex ) {
            ex.printStackTrace();
            EventLog.out.put( EventLog.ERROR, this,
                              "Failed to write file: "
                              +ex.getMessage() );
        }
    }

    protected String getExtension( String fname ) {
        int i = fname.lastIndexOf( '.' );
        return i<0?null:fname.substring( i+1 );
    }
    
    public String getDescription() {
        return "Save Document";
    }
}

