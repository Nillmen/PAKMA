package de.uniwuerzburg.physik.pakma.gui;

import java.awt.*;
import java.beans.*;
import java.awt.event.*;
import javax.swing.*;
import de.uniwuerzburg.physik.pakma.gui.action.*;

public class ToolBar extends JToolBar {
    private ButtonGroup group = null;
    private boolean collapsed = false;
    private View view;

    public ToolBar( View view ) {
        this.view = view;
    }

    public View getView() {
        return view;
    }

    public JPanel addPanel( JPanel p ) {
        super.add( p );
        return p;
    }

    public AbstractButton add( AbstractButton b ) {
        super.add( b );
        // das mit der Gruppierung ist zwar nett, aber eher verwirrend und
        // daher erstmal deaktiviert:
        if ( false ) {
            if ( b instanceof JToggleButton ) {
                if ( group==null )
                    group = new ButtonGroup();
                group.add( b );
            } else
                group = null;
        } else {
            if ( group==null )
                group = new ButtonGroup();
            if ( b instanceof JToggleButton && !(b instanceof ToolBarToggleButton) )
                group.add( b );
        }
        if ( !(b instanceof CollapseButton) )
            b.setVisible( !collapsed );
        return b;
    }

//      public AbstractButton add( AbstractButton b, String action ) {
//          if ( action!=null )
//              b.addActionListener( view.getActionListener( action ) );
//          return add( b );
//      }

    public AbstractButton add( AbstractButton b, ActionStrategy action ) {
        if ( action!=null )
            b.addActionListener( action );
        return add( b );
    }

    // ein Separator beendet immer die ButtonGroup; hoffen wir mal,
    // da� addSeparator() auf addSeparator( size ) zur�ckgreift
    public void addSeparator( Dimension size ) {
        super.addSeparator( size );
        group = null;
    }

    public CollapseButton addCollapsor( boolean collapsed ) {
        CollapseButton cb;
        this.collapsed = collapsed;
        add( cb = new CollapseButton( this, collapsed ) );
        // ein Collapsor beendet keine Gruppe, wenn es anders ein soll, dann
        // die n�chste Zeile aktivieren:
//          group = null;
        return cb;
    }

    // ----- "Komfort"-Funktionen ----

    protected ToolBarPushButton createButton( String image ) {
        return new ToolBarPushButton( image );
    }

    protected ToolBarRadioButton createRadioButton( String image ) {
        return new ToolBarRadioButton( image );
    }

    protected ToolBarToggleButton createToggleButton( String image ) {
        return new ToolBarToggleButton( image );
    }

    public AbstractButton addButton( String image ) {
        return add( createButton( image ) );
    }

//      public AbstractButton addButton( String image, String action ) {
//          return add( createButton( image ), action );
//      }

//      public AbstractButton addButton( String image, String action,
//                                       Object tool ) {
//          ToolBarPushButton b = createButton( image );
//          b.setArgument( tool );
//          return add( b, action );
//      }

    public AbstractButton addButton( String image, ActionStrategy action ) {
        return add( createButton( image ), action );
    }

    public AbstractButton addButton( String image, ActionStrategy action,
                                     Object tool ) {
        ToolBarPushButton b = createButton( image );
        b.setArgument( tool );
        return add( b, action );
    }

    public AbstractButton addRadioButton( String image ) {
        return add( createRadioButton( image ) );
    }

//      public AbstractButton addRadioButton( String image, String action ) {
//          return add( createRadioButton( image ), action );
//      }

//      public AbstractButton addRadioButton( String image, String action,
//                                            Object tool ) {
//          ToolBarRadioButton b = createRadioButton( image );
//          b.setArgument( tool );
//          return add( b, action );
//      }

    public AbstractButton addRadioButton( String image,
                                          ActionStrategy action ) {
        return add( createRadioButton( image ), action );
    }

    public AbstractButton addRadioButton( String image,
                                          ActionStrategy action,
                                          Object tool ) {
        ToolBarRadioButton b = createRadioButton( image );
        b.setArgument( tool );
        return add( b, action );
    }

    public AbstractButton addToggleButton( String image ) {
        return add( createToggleButton( image ) );
    }

    public AbstractButton addToggleButton( String image,
                                           ActionStrategy action ) {
        return add( createToggleButton( image ), action );
    }

    public AbstractButton addToggleButton( String image,
                                           ActionStrategy action,
                                           Object tool ) {
        ToolBarToggleButton b = createToggleButton( image );
        b.setArgument( tool );
        return add( b, action );
    }    
    
    public static class CollapseButton
        extends JButton implements PropertyChangeListener {
        private static final Icon collapsedIconV
            = new ResourceIcon( "images/collapse0.gif" );
        private static final Icon explodedIconV
            = new ResourceIcon( "images/collapse1.gif" );
        private static final Icon collapsedIconH
            = new ResourceIcon( "images/collapse2.gif" );
        private static final Icon explodedIconH
            = new ResourceIcon( "images/collapse3.gif" );
        private static final Insets margins =
            new Insets( 0, 0, 0, 0 );
        protected JToolBar bar;
        protected boolean collapsed = false;
        protected boolean hidden = false;
        private int barOrient;

        protected CollapseButton( JToolBar bar, boolean mode ) {
            this.bar = bar;
            this.collapsed = mode;
            setMargin( margins );
            setBorderPainted( false );
            addActionListener( new ActionStrategy() {
                    public void actionPerformed( ActionEvent e ) {
                        collapse( !collapsed );
                    }
                } );
            barOrient = bar.getOrientation();
            addPropertyChangeListener( this );
            setIcon( collapsed );
        }

        public void collapse( boolean mode ) {
            Component c;
            int i = bar.getComponentIndex( this );
            if ( i<0 )
                return;
            while ( (c=bar.getComponentAtIndex( ++i ))!=null ) {
                if ( c instanceof CollapseButton )
                    break;
                c.setVisible( !mode );
            }
            setIcon( mode );
            collapsed = mode;
        }

        public void setHidden( boolean hide ) {
            if ( hide ) {
                if ( !collapsed )
                    collapse( true );
            }
            setVisible( !hide );
            hidden = hide;
        }

        public boolean isHidden() {
            return hidden;
        }

        protected void setIcon( boolean mode ) {
            if ( bar.getOrientation()==JToolBar.VERTICAL )
                setIcon( mode?collapsedIconV:explodedIconV );
            else
                setIcon( mode?collapsedIconH:explodedIconH );
        }

        public void propertyChange( PropertyChangeEvent evt ) {
            // eigentlich ist das mehr ein Hack... Es gibt zwar eine Property
            // "orientation", aber seltsamerweise kommt kein dazugeh�riges
            // PropertyChange-Event, wenn sich die Orientierung des Balkens
            // �ndert?!
            if ( bar.getOrientation()!=barOrient ) {
                barOrient = bar.getOrientation();
                setIcon( collapsed );
            }
        }
    }
}

