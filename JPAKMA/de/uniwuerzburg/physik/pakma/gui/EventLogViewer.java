package de.uniwuerzburg.physik.pakma.gui;

import java.awt.BorderLayout;
import java.awt.Component;
import java.awt.Container;
import java.awt.Font;
import java.awt.event.ActionEvent;
import java.awt.event.ActionListener;
import java.awt.event.WindowAdapter;
import java.awt.event.WindowEvent;
import java.io.BufferedWriter;
import java.io.File;
import java.io.FileWriter;
import java.io.IOException;
import java.util.Hashtable;
import java.util.Observable;
import java.util.Observer;
import javax.swing.AbstractButton;
import javax.swing.AbstractListModel;
import javax.swing.Icon;
import javax.swing.JFileChooser;
import javax.swing.JFrame;
import javax.swing.JLabel;
import javax.swing.JList;
import javax.swing.JScrollPane;
import javax.swing.JToolBar;
import javax.swing.ListCellRenderer;
import javax.swing.ListModel;

import de.uniwuerzburg.physik.pakma.util.*;


public class EventLogViewer extends JFrame {
    protected EventList log;
    protected JToolBar toolbar;

    public EventLogViewer() {
        super( "Events" );

        AbstractButton b;
        Container content = getContentPane();
        content.setLayout( new BorderLayout() );
        log = new EventList();
        content.add( new JScrollPane( log ), BorderLayout.CENTER );
        content.add( toolbar = new JToolBar(), BorderLayout.NORTH );
        toolbar.add( b = new ToolBarPushButton( "images/save.gif" ) );
        b.addActionListener( new SaveAction() );
//          toolbar.add( b = new ToolBarPushButton( "images/trash.gif" ) );
//          b.addActionListener( new ClearLogAction() );
        toolbar.add( b = new ToolBarPushButton( "images/print.gif" ) );
        b.addActionListener( new PrintAction() );
        pack();
        setVisible( true );
        
        addWindowListener( new ExitListener() );
    }

    protected class ExitListener extends WindowAdapter {
        public void windowClosing( WindowEvent event ) {
        }
    }

//      protected class ClearLogAction implements ActionListener {
//          public void actionPerformed( ActionEvent e ) {
//          }
//      }

    protected class PrintAction implements ActionListener {
        public void actionPerformed( ActionEvent e ) {
            PrintUtilities.printComponent( log );
//              TextPrinter.print( new EventLogReader( log.getModel() ) );
        }
    }

    protected class SaveAction implements ActionListener {
        public void actionPerformed( ActionEvent e ) {
            JFileChooser chooser = new JFileChooser();
            if ( chooser.showSaveDialog( EventLogViewer.this ) ==
                 JFileChooser.APPROVE_OPTION ) {
                File f = chooser.getSelectedFile();
                try {
                    EventLog.getInstance().write( 
                        new BufferedWriter( new FileWriter( f ) ) );
                } catch ( IOException ie ) {
                    EventLog.out.put( EventLog.EXCEPTION, this,
                                      "Unable to create file '"
                                      +f.getPath()+"'" );
                }
            }
        }
    }

    protected class EventLogReader implements LineReader {
        protected ListModel model;
        protected int line;

        public EventLogReader( ListModel model ) {
            this.model = model;
            line = 0;
        }

        public String readLine() {
            if ( line>=model.getSize() )
                return null;
            else
                return model.getElementAt( line++ ).toString();
        }

        public int getLineNumber() {
            return line;
        }
    }
}


class EventList extends JList {
    public EventList() {
        setModel( new EventListModel() );
        setFont( new Font( "Monospaced",
                           java.awt.Font.PLAIN, 12 ) );
        setCellRenderer( new EventCellRenderer() );
    }
}

class EventListModel extends AbstractListModel implements Observer {
    public EventListModel() {
        EventLog.getInstance().addObserver( this );
    }

    protected void finalize() throws Throwable {
	super.finalize();
        EventLog.getInstance().deleteObserver( this );
    }

    public Object getElementAt( int index ) {
        return EventLog.getInstance().getEntry( index );
    }

    public int getSize() {
        return EventLog.getInstance().getSize();
    }

    public void update( Observable o, Object arg ) {
        if ( arg==null )
            fireIntervalRemoved( this, 0, Integer.MAX_VALUE );
        else
            fireIntervalAdded( this, getSize()-1, getSize()-1 );
    }
}

class EventCellRenderer extends JLabel implements ListCellRenderer {
    private static Hashtable icons = new Hashtable();
    private static Icon empty = null; 

    public static Icon getIcon( int priority ) {
        Integer key = new Integer( priority );
        Icon icon = (Icon)icons.get( key );
        if ( icon==null ) {
            icon = new ResourceIcon( "images/ev_icon"+key+".gif" );
            if ( icon!=null )
                icons.put( key, icon );
        }
        return icon;
    }

    public EventCellRenderer() {
        setOpaque( true );
        if ( empty==null )
            empty = new ResourceIcon( "images/ev_empty.gif" );
    }

    public Component getListCellRendererComponent( JList list,
                                                   Object value,
                                                   int index,
                                                   boolean isSelected,
                                                   boolean cellHasFocus ) {
        setEnabled( list.isEnabled() );
        setFont( list.getFont() );
        setText( value.toString() );
        if ( value instanceof EventEntry ) {
            Icon i = getIcon( ((EventEntry)value).getPriority() );
            setIcon( i==null?empty:i );
        } else
            setIcon( empty );
        if ( isSelected ) {
            setBackground( list.getSelectionBackground() );
            setForeground( list.getSelectionForeground() );
        } else {
            setBackground( list.getBackground() );
            setForeground( list.getForeground() );
        }

        return this;
    }
}
