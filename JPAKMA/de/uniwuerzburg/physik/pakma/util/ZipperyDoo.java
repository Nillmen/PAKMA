//
//  ZipperyDoo.java
//  jpakma
//
//  Created by Stefan Sch�nberger on Wed Jul 07 2004.
//  Copyright (c) 2004 Stefan Sch�nberger. All rights reserved.
//

package de.uniwuerzburg.physik.pakma.util;

import java.net.*;
import java.io.*;
import java.util.*;
import java.util.zip.*;


/**
 * ZipperyDoo ist eine kleine Helper-Klasse f�r Zip-Dateien.
 **/
public class ZipperyDoo {
    private final static boolean DEBUG = false;
    private final static int BUFSIZE = 8096;
    private byte[] buf = new byte[BUFSIZE];
    private File cacheDir = null;

    public ZipperyDoo() {
        this( (URL)null );
    }

    public ZipperyDoo( URL zip ) {
        open( zip );
    }

    public ZipperyDoo( InputStream stream ) {
        open( stream );
    }
    
    /**
     * �ffnet eine Zip-Datei und extrahiert alle darin enthaltenen Dateien in
     * ein Cache-Verzeichnis.
     **/
    public boolean open( URL zip ) {
        emptyCache();
        return unzip( zip )!=null;
    }

    /**
     * �ffnet einen Stream, der zu einer Zip-Datei geh�ren mu� und extrahiert
     * alle darin enthaltenen Dateien in ein Cache-Verzeichnis.
     **/
    public boolean open( InputStream stream ) {
        emptyCache();
        return unzip( stream )!=null;
    }
    
    /**
     * Liefert das Cache-Verzeichnis. Praktisch, falls man selbst darin
     * Operationen ausf�hren m�chte (Kopieren von Dateien).
     **/
    public File getCacheDirectory() {
        return createCache();
    }

    /**
     * Liefer eine Liste aller Dateien, die sich im Zip-File befinden (und
     * die nun im Cache-Verzeichnis residieren). R�ckgabewert ist null,
     * wenn kein Cache-Verzeichnis existiert bzw. noch keine Zip-Datei
     * expandiert wurde.
     **/
    public File[] listFiles() {
        return cacheDir!=null?cacheDir.listFiles():null;
    }
    
    /**
     * Packt das Cache-Verzeichnis zu einem Zip zusammen, der Name der Datei
     * entspricht dem Cache-Verzeichnis und die Datei befindet sich im
     * tempor�ren Verzeichnis.
     **/
    public File pack() {
        return pack( null );
    }

    /**
     * Packt das Cache-Verzeichnis zu einem Zip zusammen, die Ausgabedatei
     * mu� beschreibbar sein.
     **/
    public File pack( File destFile ) {
        return zip( destFile );
    }
    
    /**
     * Kopiert eine Datei in das Cache-Verzeichnis. Sollte dort bereits eine
     * gleichnamige Datei existieren, wird sie �berschrieben. Mit dieser
     * Funktion kann keine Verzeichnishierarchie erzeugt werden.
	 **/
	public boolean add( File file ) {
        try {
            FileInputStream in = new FileInputStream( file );
            boolean done = add( in, file.getName() );
            in.close();
            return done;
        } catch ( Exception e ) {
        }
        return false;
    }

    /**
     * Kopiert den Inhalt eines Streams in eine Datei in das Cache-Verzeichnis.
     * Sollte dort bereits eine gleichnamige Datei existieren, wird sie
     * �berschrieben. Mit dieser Funktion kann keine Verzeichnishierarchie
     * erzeugt werden.
	 **/
    public boolean add( InputStream stream, String name ) {
        if ( stream==null || name==null )
            return false;
        if ( cacheDir==null )
            createCache();
        if ( cacheDir==null )
            return false;
        try {
            File dest = new File( cacheDir, name );
            dest.deleteOnExit();
            FileOutputStream out = new FileOutputStream( dest );
            boolean done = copy( stream, out );
            out.close();
            return done;
        } catch ( Exception e ) {
        }
        return false;
    }
    
    /**
     * Versucht ein tempor�res Verzeichnis zu erstellen. R�ckgabewert ist
     * null, falls es nicht m�glich war.
     *
     * Das Verzeichnis wird im Temp-Verzeichnis angelegt und sp�testens bei
     * beenden der VM wieder gel�scht.
     **/
    public static File createTempDir() {
        String dirName = makeTempName( "Zip" );
        File dir = new File( System.getProperty( "java.io.tmpdir" ), dirName );
        try {
            if ( dir.mkdirs() )
                dir.deleteOnExit();
            else
                dir = null;
        } catch ( Exception ex ) {
            dir = null;
        }
        return dir;
    }

    /**
     * Erzeugt einen Namen f�r ein tempor�res Objekt (Verzeichnis/Datei).
     * Achtung: derzeit wird die Zeit in den Namen verwurstet um Konflikte
     * zu vermeiden; die PID w�re besser, aber dazu m��te ich erstmal wissen,
     * wie man die in Java erf�hrt.
     **/
    public static String makeTempName( String type ) {
        if ( type==null )
            type = "";
        return "jpakma"+type+"_"+System.currentTimeMillis()+"_"+((int)(Math.random()*999)+1);
    }

    /**
     * Erzeugt ein tempor�res Cache-Verzeichnis, sofern noch keines existiert.
     **/
    protected File createCache() {
        if ( cacheDir==null )
            cacheDir = createTempDir();
        return cacheDir;
    }
    
    /**
     * L�scht den Cache, sofern einer existiert.
     **/
    protected void clearCache() {
        if ( cacheDir!=null ) {
            // alten M�ll wegr�umen
            File[] files = listFiles();
            for ( int i=0; i<files.length; i++ ) {
                try {
                    files[i].delete();
                } catch ( Exception e ) {
                }
            }
        }
    }        
    
    /**
     * Diese Methode stellt ein leeres Cache-Verzeichnis zur Verf�gung. Ein
     * bereits existierendes Verzeichnis wird geleert, falls noch kein
     * Verzeichnis existiert, wird es angelegt.
     **/
    protected void emptyCache() {
        if ( cacheDir!=null )
            clearCache();
        else
            createCache();
    }
    
    protected File unzip( URL url ) {
        if ( url==null || cacheDir==null )
            return null;
        
        try {
            return unzip( new BufferedInputStream( url.openStream() ) );
        } catch ( Exception e ) {
            System.out.println( "ZipperyDoo.unzip: no input from "+url );
            return null;
        }
    }
    
    protected File unzip( InputStream stream ) {
        if ( stream==null || cacheDir==null )
            return null;
        
        ZipInputStream zip = null;
        try {
            zip = new ZipInputStream( stream );
        } catch ( Exception e ) {
            System.out.println( "ZipperyDoo.unzip: no input from stream "+stream );
            return null;
        }
        
        ZipEntry entry = null;
        try {
            while ( (entry = zip.getNextEntry())!=null ) {
                File f = cacheZipEntry( entry, zip, cacheDir );
                if ( DEBUG && f==null )
                    System.out.println( "unzip: failed to cache: "+entry.getName() );
            }
        } catch ( Exception e ) {
        }
        try {
            zip.close();
        } catch ( Exception e ) {
        }
        return cacheDir;
    }

    protected File cacheZipEntry( ZipEntry entry, InputStream in, File dir ) {
        if ( DEBUG )
            System.out.println( "cacheZipEntry: "+entry.getName() );
        File subdir, file = new File( entry.getName() );
        if ( entry.isDirectory() ) {
            subdir = file;
            file = null;
        } else
            subdir = file.getParentFile();
        if ( subdir!=null ) {
            File sdir = new File( dir, subdir.getPath() );
            try {
                sdir.mkdirs();
                sdir.deleteOnExit();
                if ( file!=null )
                    file = new File( dir, file.getPath() );
                if ( DEBUG )
                    System.out.println( "cacheZipEntry: subdir created: "+sdir.getPath() );
            } catch( Exception e ) {
                file = null;
            }
        } else {
            file = new File( dir, entry.getName() );
        }
        
        if ( file==null )
            return subdir;
        
        try {
            FileOutputStream out = new FileOutputStream( file );
            file.deleteOnExit();
            copy( in, out );
            out.close();
        } catch ( Exception e ) {
            if ( DEBUG )
                System.out.println( "cacheZipEntry: can't stream to file: "+file.getPath() );
            return null;
        }

        return file;
    }
    
    protected void finalize() throws Throwable {
        super.finalize();
        if ( cacheDir!=null ) {
            clearCache();
            cacheDir.delete();
            cacheDir = null;
        }
    }

    protected File zip( File file ) {
        File zip = file;

        if ( cacheDir==null )
            return null;
        File[] files = listFiles();
        if ( files==null )
            return null;
        if ( zip==null ) {
            try {
                zip = File.createTempFile( cacheDir.getName(), ".zip" );
            } catch ( Exception e ) {
                return null;
            }
        }
        
        FileOutputStream fout = null;
        try {
            fout = new FileOutputStream( zip );
        } catch ( Exception e ) {
            if ( file==null )
                zip.delete();
            return null;
        }
            
        ZipOutputStream out = new ZipOutputStream( fout );
        out.setMethod( ZipOutputStream.DEFLATED );
        out.setLevel( Deflater.DEFAULT_COMPRESSION );
        for ( int i=0; i<files.length; i++ ) {
            ZipEntry entry = new ZipEntry( files[i].getPath() );
            try {
                out.putNextEntry( entry );
                try {
                    FileInputStream in = new FileInputStream( files[i] );
                    copy( in, out );
                    in.close();
                } catch ( Exception eCopy ) {
                }
                out.closeEntry();
            } catch ( Exception e ) {
            }
        }
        try {
            out.close();
        } catch ( Exception e ) {
            // umpf...
        }
        
        return zip;
    }
    
    protected boolean copy( InputStream in, OutputStream out ) {
        int read = 0;        
        try {
            while ( (read = in.read( buf, 0, BUFSIZE ))!=-1 ) {
                out.write( buf, 0, read );
            }
            return true;
        } catch ( Exception eReadWrite ) {
        }
        return false;
    }
}
