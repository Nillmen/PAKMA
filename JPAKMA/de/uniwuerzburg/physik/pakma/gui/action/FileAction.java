package de.uniwuerzburg.physik.pakma.gui.action;

import java.util.*;
import java.io.*;
import java.beans.*;
import javax.swing.*;

public abstract class FileAction extends ActionStrategy {
    private static File defaultOutDir = null;
    private static File defaultInDir = null;

    protected File getOutputFile( String filter ) {
        return getOutputFile( filter==null?null:(new String[]{ filter }) );
    }

    protected File getOutputFile( String[] filter ) {
        File retval = null;
        JFileChooser chooser = new JFileChooser();

        if ( filter!=null )
            setFileFilter( chooser, filter );
        if ( defaultOutDir!=null )
            chooser.setCurrentDirectory( defaultOutDir );
        if ( chooser.showSaveDialog( null )==JFileChooser.APPROVE_OPTION ) {
            File f = chooser.getSelectedFile();
            defaultOutDir = chooser.getCurrentDirectory();
            if ( f.exists() ) {
                int o = JOptionPane.showConfirmDialog( null,
                            LT( "Do you want to overwrite file '" )
                                                       +f.getName()+"'?",
                            LT( "File exists!" ),
                            JOptionPane.YES_NO_OPTION,
                            JOptionPane.WARNING_MESSAGE );
                if ( o!=JOptionPane.YES_OPTION )
                    f = null;
            }
            retval = f;
        }

        return retval;
    }

    protected File getInputFile( String filter ) {
        return getInputFile( filter, null );
    }

    protected File getInputFile( String filter, FilePreview viewer ) {
        return getInputFile( filter==null?null:(new String[]{ filter }),
                             viewer );
    }

    protected File getInputFile( String[] filter, FilePreview viewer ) {
        File retval = null;
        JFileChooser chooser = new JFileChooser();

        if ( filter!=null )
            setFileFilter( chooser, filter );
        if ( viewer!=null ) {
            chooser.setAccessory( viewer );
            chooser.addPropertyChangeListener( viewer );
        }
        if ( defaultInDir!=null )
            chooser.setCurrentDirectory( defaultInDir );
        if ( chooser.showOpenDialog( null )==JFileChooser.APPROVE_OPTION ) {
            retval = chooser.getSelectedFile();
            defaultInDir = chooser.getCurrentDirectory();
        }
        if ( viewer!=null )
            chooser.removePropertyChangeListener( viewer );

        return retval;
    }

    protected void setFileFilter( JFileChooser c, String[] f ) {
        for ( int i=0; i<f.length; i++ )
            c.addChoosableFileFilter( new CustomFileFilter( f[i] ) );
    }

    public abstract static class FilePreview extends JComponent
        implements PropertyChangeListener {
        private File currentFile = null;

        public File getCurrentFile() {
            return currentFile;
        }

        public abstract void previewFile( File file );

        public void propertyChange( PropertyChangeEvent e ) {
            String prop = e.getPropertyName();
            if ( prop.equals( JFileChooser.SELECTED_FILE_CHANGED_PROPERTY ) ) {
                currentFile = (File)e.getNewValue();
                if ( isShowing() ) {
                    previewFile( currentFile );
                    repaint();
                }
            }
        }
    }

    public static class CustomFileFilter extends javax.swing.filechooser.FileFilter {
        public final static char EXT_DELIM = '.';
        private String description;
        private Vector extensions;
        
        public CustomFileFilter( String filter ) {
            extensions = new Vector();
            int i = filter.indexOf( '|' );
            if ( i<0 ) {
                description = filter;
                extensions.add( "" );
            } else {
                description = filter.substring( 0, i );
                filter = filter.substring( i+1 );
                i = filter.indexOf( ',' );
                while ( i>=0 ) {
                    if ( i>0 )
                        extensions.add( filter.substring( 0, i ) );
                    filter = filter.substring( i+1 );
                    i = filter.indexOf( ',' );
                }
                if ( filter.length()>0 )
                    extensions.add( filter );
            }
        }
        
        public boolean accept( File f ) {
            if ( f.isDirectory() )
                return true;
            
            String extension = getExtension( f );
            if ( extension!=null ) {
                for ( int i=0; i<extensions.size(); i++ ) {
                    String ext = (String)extensions.get( i );
                    if ( extension.equalsIgnoreCase( ext ) )
                        return true;
                }
            }
            
            return false;
        }
        
        public String getDescription() {
            return description;
        }
        
        protected String getExtension( File f ) {
            String name = f.getName();
            int i = name.lastIndexOf( EXT_DELIM );
            return i<0?"":name.substring( i+1 );
        }
    }
}
