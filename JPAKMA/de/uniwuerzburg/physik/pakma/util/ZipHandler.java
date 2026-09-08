package de.uniwuerzburg.physik.pakma.util;

import java.io.File;
import java.io.FileNotFoundException;
import java.io.FileOutputStream;
import java.io.FileReader;
import java.io.FileWriter;
import java.io.FilenameFilter;
import java.io.IOException;
import java.io.FileInputStream;
import java.util.StringTokenizer;
import java.util.Vector;
import java.util.zip.Deflater;
import java.util.zip.ZipEntry;
import java.util.zip.ZipInputStream;
import java.util.zip.ZipOutputStream;

// Diese Klasse gehört nicht nach de.uniwuerzburg.physik.pakma.util, da sie
// keine allgemein verwendbaren Funktionen enthält, sondern nur für das
// MultiImageWidget zuständig ist und auch nur dort verwendet wird.
// Also... ab in MultiImageWidget.java... oder möglicherweise kommt man
// komplett ohne diese Klasse aus bzw. mit einer stark reduzierten Variante.

/**
 * @author crishn
 *
 * class ZipHandler.java (Project JPakma)
 * This class provides a static method to extract Images from a Zip file with a certain signature
 **/
public class ZipHandler {

	public ZipHandler() throws Exception {
		boolean success = createArchive();
		System.out.println( success );
		if ( !success )
            throw new Exception( "Creating archive failed!" );
	}

	private File zipFile = null;
	private File archive = null;
	private File header = null;

	private String experimentName = null;
	private String[] dofNames = null;
	private int dof = 0;

	/**
	 * @return all Files that should be in the archive with the specific signature
	 **/
	public boolean zip( File zipFile ) throws Exception {
		if ( zipFile==null )
			return false;
		this.zipFile = zipFile;
		File[] files = archive.listFiles();
		if ( files==null )
			return false;
		ZipOutputStream zos = new ZipOutputStream( new FileOutputStream( zipFile ) );
		for ( int i=0; i<files.length; i++ ) {
			ZipEntry ze = new ZipEntry( files[i].getName() );
			zos.setMethod( ZipOutputStream.DEFLATED );
			zos.setLevel( Deflater.BEST_COMPRESSION );
			zos.putNextEntry( ze );
			FileInputStream instream = new FileInputStream( files[i] );
			int read;
			byte[] data = new byte[4096];
			while ( (read = instream.read( data, 0, 4096 ))!=-1 ) {
				zos.write( data, 0, read );
			}
			zos.closeEntry();
		}
		zos.close();
		return true;
	}

	public void finalize() {
		cleanArchive();
	}

	public boolean createArchive() {
		if ( archive!=null && archive.isDirectory() )
			return true;

		try {
			//archive = File.createTempFile( "archiv", "ibe" )
			String tmpdir = System.getProperty( "java.io.tmpdir" );
			String pathSeparator = System.getProperty( "file.separator" );
			archive = new File( tmpdir + pathSeparator + "ibe_archive" );
			archive.deleteOnExit();
			if ( !archive.mkdirs() ) {
				archive = null;
				System.err.println( "Cannot create Archive directory!" );
				return false;
			} else {
				header = new File( archive, "ibe.txt" );
				header.deleteOnExit();
				System.out.println( "Created Archive " + archive.toString() );
				return true;
			}
		} catch ( Exception e ) {
			archive = null;
			header = null;
			System.err.println( "Creating archive failed!" );
		}
		return false;
	}

	public void cleanArchive() {
		if ( archive==null )
			return;
		File[] files = archive.listFiles();
		if ( files!=null && files.length!=0 ) {
			for ( int i=0; i<files.length; i++ ) {
				files[i].delete();
			}
		}
		archive.delete();
		archive = null;
		header = null;
	}

	public File[] listFiles() {
		if ( archive == null )
			return null;

		File[] out = archive.listFiles( new FilenameFilter() {
			public boolean accept( File dir, String name ) {
				if ( dir.equals( archive ) ) {
					if ( name.endsWith( ".jpg" ) ) {
						return true;
					}
					if ( name.endsWith( ".JPG" ) ) {
						return true;
					}
				}
				return false;
			}
		} );
		return out;
	}

	private File buildDir( String entry ) throws IOException {
		StringTokenizer tokenizer = new StringTokenizer( entry, "/" );
		int tokens = tokenizer.countTokens() - 1;
		StringBuffer directory = new StringBuffer();
		File dir = null;
		for ( int i=0; i<tokens; i++ ) {
			directory.append( tokenizer.nextToken() + "/" );
		}
		dir = new File( directory.toString() );
		dir.mkdirs();
		return dir;
	}

	public boolean unzip( File zipfile ) throws Exception {
		if ( zipfile==null || archive==null)
			return false;

		zipFile = zipfile;
		ZipInputStream instream = new ZipInputStream( new FileInputStream( zipfile ) );
		ZipEntry entry = null;
		byte[] data = new byte[1024];
		int read = 0;
		//get specific File from archive
		FileOutputStream outstream = null;
		while ( (entry = instream.getNextEntry())!=null ) {
			try {
				File file = new File( archive, entry.getName() );
				file.deleteOnExit();
				outstream =	new FileOutputStream( file );
			} catch ( FileNotFoundException e ) {
				File outfile = buildDir( entry.getName() );
				outstream =	new FileOutputStream( new File( outfile, entry.getName() ) );
			}
			while ( (read = instream.read( data, 0, 1024 ))!=-1 ) {
				outstream.write( data, 0, read );
			}
			outstream.flush();
			outstream.close();
		}
		instream.close();
		header = new File( archive, "ibe.txt" );
		if ( header.isFile() && header.exists() )
            return true;
		return false;
	}

	public boolean writeHeader( String experimentName, int dof,	String[] dofNames ) {
		try {
			FileWriter outstream = new FileWriter( header );
			// write the name:
			outstream.write( "ExperimentName: " + experimentName + "\n" );
			// write the DOF:
			outstream.write( "DegreesOfFreedom: " + dof + "\n" );
			// write dofNames:
			for ( int i=0; i<dofNames.length; i++ ) {
				String index = "DOF index" + (i + 1) + ": ";
				outstream.write( index + dofNames[i] + "\n" );
			}
			outstream.flush();
			outstream.close();
			return true;
		} catch ( FileNotFoundException e ) {
		} catch ( IOException e ) {
		}
		return false;
	}

	public void readHeader() {
		try {
			FileReader reader = new FileReader( header );
			String input = "";
			int read = -1;
			while ( (read = reader.read())!=-1 ) {
				input += (char)read;
			}
			reader.close();
			//System.out.println( "INPUT:\n" + input );
			StringTokenizer tokenizer = new StringTokenizer( input, "\n" );
			Vector v = new Vector();
			while ( tokenizer.hasMoreTokens() ) {
				String line = tokenizer.nextToken();
				//System.out.println( "LINE read: \"" + line + "\"" );
				StringTokenizer linetokenizer = new StringTokenizer( line );
				while ( linetokenizer.hasMoreTokens() ) {
					String description = linetokenizer.nextToken();
					if ( description.equals( "ExperimentName:" ) ) {
						//System.out.println( "Found experiment name" );
						experimentName = linetokenizer.nextToken();
					}
					if ( description.equals( "DegreesOfFreedom:" ) ) {
						System.out.println( "Found DOF" );
						dof = Integer.parseInt( linetokenizer.nextToken() );
					}
					for ( int i=1; i<=10; i++ ) {
						if ( description.equals( "index" + i + ":" ) ) {
							//System.out.println("index found");
							v.add( linetokenizer.nextToken() );
						}
					}						
				}
			}
			dofNames = (String[])v.toArray( new String[ v.size() ] );
		} catch ( FileNotFoundException e ) {
		} catch ( IOException e ) {
		} catch ( NumberFormatException e ) {
		} catch ( NullPointerException e ) {
        }
	}

	/**
	 * copys the File from into archive directory
	 * @param from
	 **/
	public void copy( File from ) {
		if ( archive==null )
            return;
		try {
			File to = new File( archive, from.getName() );
			to.deleteOnExit();
			FileReader reader = new FileReader( from );
			FileWriter writer = new FileWriter( to );
			int read = -1;
			while ( (read = reader.read())!=-1 ) {
				writer.write( read );
			}
			reader.close();
			writer.close();
		} catch ( FileNotFoundException e ) {
		} catch ( IOException e ) {
		}
	}

	/**
	 * Copies File from to File to.
	 * Copy operation should be within the archive
	 * @param from
	 * @param to
	 **/
	public void copy( File from, File to ) {
        if ( archive==null )
            return;
        try {
            to.deleteOnExit();
            FileReader reader = new FileReader( from );
            FileWriter writer = new FileWriter( to );
            int read = -1;
            while ( (read = reader.read())!=-1 ) {
                writer.write( read );
            }
            reader.close();
            writer.close();
        } catch ( FileNotFoundException e ) {
        } catch ( IOException e ) {
        }
    }

	public String getExperimentName() {
		return experimentName;
	}

	public int getDOF() {
		return dof;
	}

	public String[] getDOFNames() {
		return dofNames;
	}

	public File getArchive(){
		return archive;
	}
}
