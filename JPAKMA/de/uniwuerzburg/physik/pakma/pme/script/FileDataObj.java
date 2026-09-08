package de.uniwuerzburg.physik.pakma.pme.script;

import java.io.*;
import java.net.*;

public abstract class FileDataObj extends DataObj {
    private URLConnection connection = null;

    public FileDataObj( String name ) {
        open( name );
    }

    protected void finalize() throws Throwable {
	super.finalize();
        close();
    }

    static public FileDataObj createInputFile( String name ) {
        return new InputFileDataObj( name );
    }

    static public FileDataObj createOutputFile( String name ) {
        return new OutputFileDataObj( name );
    }

    public boolean isInput() {
        return connection!=null && connection.getDoInput();
    }

    public boolean isOutput() {
        return connection!=null && connection.getDoOutput();
    }

    public boolean isOpen() {
        return connection!=null;
    }

    public boolean open( String name ) {
        try {
            URL url = new URL( name );
            connection = url.openConnection();
        } catch ( Exception e ) {
            connection = null;
            return false;
        }
        return true;
    }

    public void close() {
        connection = null;
    }

    public String getType() {
        return "file";
    }

    public boolean isTrue() {
        return isOpen();
    }

    public boolean isConst() {
        return false;
    }

    public long getIntValue() {
        return 0; // wie w�rs mit Dateiposition?
    }

    public double getRealValue() {
        return (double)getIntValue();
    }

    public String getStringValue() {
        return connection==null?"":connection.getURL().toString();
    }

    protected URL getURL() {
        return connection.getURL();
    }

    protected URLConnection getConnection() {
        return connection;
    }

    public DataObj op_add( DataObj value ) {
        return DataObj.NULL;
    }

    public DataObj op_sub( DataObj value ) {
        return DataObj.NULL;
    }

    public DataObj op_mul( DataObj value ) {
        return DataObj.NULL;
    }

    public DataObj op_div( DataObj value ) {
        return DataObj.NULL;
    }

    public DataObj op_neg() {
        return DataObj.NULL;
    }

    public int op_cmp( DataObj value ) {
        return 0;
    }
}

class InputFileDataObj extends FileDataObj {
    private InputStream stream = null;

    public InputFileDataObj( String name ) {
        super( name );
    }

    public boolean open( String name ) {
        if ( super.open( name ) ) {
            try {
                URLConnection c = getConnection();
                c.setDoInput( true );
                c.connect();
                stream = new BufferedInputStream( c.getInputStream() );
            } catch ( Exception e ) {
                stream = null;
                super.close();
                return false;
            }
        }
        return true;
    }

    public void close() {
        if ( stream!=null ) {
	        	try 	{
	        		stream.close();
	        	} catch ( Exception e ) {
	        	} finally {
	        		stream = null;
	        	}
        }
        super.close();
    }
}

class OutputFileDataObj extends FileDataObj {
    private OutputStream stream = null;

    public OutputFileDataObj( String name ) {
        super( name );
    }

    public boolean open( String name ) {
        if ( super.open( name ) ) {
            try {
                URLConnection c = getConnection();
                c.setDoOutput( true );
                c.connect();
                stream = new BufferedOutputStream( c.getOutputStream() );
            } catch ( Exception e ) {
                stream = null;
                super.close();
                return false;
            }
        }
        return true;
    }

    public void close() {
        if ( stream!=null ) {
	        	try 	{
	        		stream.close();
	        	} catch ( Exception e ) {
	        	} finally {
	        		stream = null;
	        	}
        }
        super.close();
    }
}
