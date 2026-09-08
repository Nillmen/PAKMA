package de.uniwuerzburg.physik.pakma.gui.widget;

import java.util.*;
import java.awt.*;
import java.awt.event.*;
import javax.swing.*;
import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.util.*;
import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.gui.control.*;
import de.uniwuerzburg.physik.pakma.gui.command.*;
import de.uniwuerzburg.physik.pakma.gui.action.*;
import de.uniwuerzburg.physik.pakma.gui.dlg.*;
import de.uniwuerzburg.physik.pakma.pme.script.*;

/**
 * <P>Widget ist die Basisklasse aller graphischen Elemente, die zur
 * Visualisierung von Datensätzen (WidgetModel-Klasse) im Dokument
 * (Document-Klasse) dienen. Eingefügt werden Widgets auf dem
 * WidgetPanel, das als Container für Widget spezielle Methoden
 * besitzt.</P>
 *
 * <P>Widgets können verschiedenen affinen Transformationen
 * unterworfen werden (Drehung, Scherung). Da die zugrundeliegende
 * Zeichenfläche der JComponent nicht transformiert wird, sondern
 * stehts ein Rechteck im User-Koordinatenssystem bleibt, muﬂ es bei
 * der Transformation an die geänderte Ausdehnung des Zeichenobjektes
 * angepaﬂt werden. Deswegen wurde es notwendig für das Widget zwei
 * Ausdehnungrechtecke zu definieren:</P>
 *
 * <UL>
 *   <LI>das <em>bounding rectangle</em> wie es bereits von der
 *       JComponent her bekannt ist, das die Ausdehnung im
 *       untransformierten Koordinatensystem festlegt und sich
 *       dynamsich an die Ausdehnung des transformierten Objektes
 *       anpaﬂt</LI>
 *   <LI>und das <em>paint rectangle</em> das die Ausdehnung des
 *       Objektes im transformierten <em>Paint</em>-Koordinatensystem
 *       angibt. Diese Ausdehnung ist für das Zeichnen des Objektes
 *       relevant, nicht (!) das bounding rectangle der JComponent.
 * </UL>
 *
 * <P>Noch ein Wort zu den Bezeichnungen: als User-Koordinatensystem
 * wird in der JFC-Dokumentation das (geräteunabhängige)
 * Koordinatensystem der Swing-Komponenten bezeichnet, die beim
 * Rendern dann auf das geräteabhängige Device-Koordinatensystem
 * abgebildet werden. Das hier eingeführte Paint-Koordinatensystem
 * stellt also eine weitere Ebene dar, die auf das
 * User-Koordinatensystem aufsetzt und nur für das jeweilige Widget
 * innerhalb der paintXXX()-Methoden aktiv ist. Die
 * Paint-Koordinatensysteme der Widgets sind untereinander unabhängig,
 * alle benutzen hingegen das gleiche User-Koordinatensystem.</P>
 *
 * @see WidgetPanel
 * @see WidgetModel
 * @version $Revision: 1.83 $
 **/

public abstract class Widget extends JComponent
                             implements Observer, Cloneable, KeyListener {
    public final static String ATTR_BORDER = "border";
    private WidgetModifier modifier = null;
    private static GroupSubmenu groupsMenu = null;
    protected boolean isAntiAliased = true;
    private boolean designMode = true;
    private boolean lockedMode = false;
    private final static boolean debugMode = false;

    protected WidgetPanel panel;
    protected WidgetModel model;
    protected Color color;
    protected String displayName;
    protected int border = 1;

    public Widget() {
        this( null );
    }

    public Widget( WidgetModel model ) {
        setColor( getPreferredColor() );
        addKeyListener( this );
        setModel( model );
    }

    /**
     * diese Methode wird von Widgets ueberschrieben, die andere Widgets
     * enthalten (z.B. WidgetDecorator)
     **/
    public Widget getWidget() {
        return this;
    }    

    /**
     * diese Methode liefert das "innerste" Widget. Sinnvoll ist das bei
     * Widgets mit WidgetDecorator-Objekten: angewendet auf den Decorator
     * liefert das immer das enthaltene Widget, egal wieviele Decorator-Objekte
     * um dieses Widget herum geschachtelt wurden.
     **/
    public Widget getInnermostWidget() {
        Widget w = getWidget();
        while ( w.getWidget()!=w )
            w = w.getWidget();
        return w;
    }
    
    /**
     * Diese Methode liefert den aktuell mit dem Widget verbundenen Modifier,
     * gibt es keinen ist der Rueckgabewert null
     **/
    public WidgetModifier getModifier() {
        return modifier;
    }

    /**
     * ein WidgetModifier, der mit diesem Widget verbunden wird, registriert sich
     * ueber diese Methode bei dem Widget. Ausserhalb der WidgetModifier-Klasse
     * darf diese Methode daher nicht aufgerufen werden
     **/
    protected void setModifier( WidgetModifier modifier ) {
        this.modifier = modifier;
    }

    /**
     * Unterstützung für Mehrsprachenunterstützung. Der Methodenaufruf
     * <code>LT("string")</code> ist eine bequeme Kurzform von
     * <code>LocalizedStrings.get("string")</code>.
     **/
    public final static String LT( String text ) {
        return LocalizedStrings.get( text );
    }

    /**
     * Legt die Einstellung fest, ob Antialiasing beim Zeichnen auf den Grafikkontext verwendet
     * werden soll.
     **/
    public void setAntiAliased( boolean b ) {
        isAntiAliased = b;
    }

    /**
     * Gibt die Einstellung zurück, ob Antialiasing beim Zeichnen auf den Grafikkontext verwendet
     * werden soll oder nicht.
     **/
    public boolean getAntiAliased() {
        return isAntiAliased;
    }

    public boolean isDesignMode() {
        return designMode;
    }

    public void setDesignMode( boolean design ) {
        designMode = design;
        if ( this instanceof DesignTool )
            setVisible( design );
        setToolTipText( design?getDisplayName():null );
    }

    public static boolean isDebugMode() {
        return debugMode;
    }

    protected void removeSeletionOnMe() {
        if ( panel!=null ) {
            View view = panel.getView();
            if ( view!=null ) {
                SelectionManager sm = view.getSelection();
                if ( sm!=null ) {
                    sm.removeFromSelection( getModifier() );
                }
            }
        }
    }        

    public void setVisible( boolean b ) {
        if ( designMode && !b )
            removeSeletionOnMe();
        super.setVisible( b );
    }
    
    public void setLocked( boolean locked ) {
        if ( locked && !lockedMode ) {
            // dieses Widget aus der Selektion nehmen.
            removeSeletionOnMe();
        }
        lockedMode = locked;
    }

    public boolean isLocked() {
        return lockedMode;
    }
    
    public WidgetModifier getMoveModifier() {
        return new ResizeModifier( this );
    }

    public WidgetModifier getResizeModifier() {
        return new ResizeModifier( this );
    }

    public WidgetModifier getRotateModifier() {
        return new RotateModifier( this );
    }

    public WidgetModifier getShearModifier() {
        return null;
    }

    public Command getMoveCommand( WidgetModel wm,
                                   double x, double y ) {
        return new MoveWidgetCommand( wm, new Point( (int)x, (int)y ) );
    }

    public Command getMoveCenterCommand( WidgetModel wm,
                                         double x, double y ) {
        return new MoveWidgetCenterCommand( wm, x, y );
    }
    
    public Command getResizeCommand( WidgetModel wm,
                                     double w, double h ) {
        return new ResizeWidgetCommand( wm, null,
                                        new Dimension( (int)w, (int)h ) );
    }

    public Command getRotateCommand( WidgetModel wm, double angle ) {
        return null;
    }

    public Command getShearCommand( WidgetModel wm, double angle ) {
        return null;
    }

    public boolean contains( int x, int y ) {
        if ( isLocked() )
            return false;
        return super.contains( x, y );
    }
    
    public boolean stayOnTop() {
        return false;
    }

    /**
     * Diese Methode gibt die bevorzugte Gröﬂe bei einem bestimmten
     * Vergröﬂerungsfaktor (0=normal) zurück. Ist für das Widget keine
     * bevorzugte Gröﬂe festgelegt, so ist der Rückgabewert
     * <code>null</code>.
     *
     * @param size Vergröﬂerungsfaktor (0=normal)
     * @return ein <code>Dimension</code>-Exemplar mit der bevorzugten
     *         Gröﬂe oder null, wenn keine bevorzugte Gröﬂe definiert
     *         ist
     **/
    public Dimension getPreferredSize( int size ) {
        return null;
    }

    public Dimension getPreferredSize() {
        return getPreferredSize( 0 );
    }

    /**
     * Liefert einen bevorzugten Prefix für die Namensgebung des Widgets im
     * Document.
     **/
    public String getPreferredName() {
        return null;
    }

    /**
     * Der Rückgabewert dieser Methode stellt die bevorzugte Farbe
     * dar. Ist für das Widget keine bevorzugte Farbe festgelegt, so
     * ist der Rückgabewert <code>null</code>.
     *
     * @return ein <code>Color</code>-Exemplar mit der bevorzugten
     *         Farbe oder null, wenn keine bevorzugte Farbe definiert
     *         ist
     **/
    public Color getPreferredColor() {
        return Color.blue;
    }

    /**
     * Der Rueckgabewert legt fest, auf welchem Panel dieses Widget angezeigt
     * werden soll. Der Standardwert ist <code>null</code>, dadurch wird beim
     * Erzeugen des Widgets die ID des Panels uebernommen, auf der das Widget
     * erzeugt wurde. Durch Ueberschreiben dieser Methode laesst sich erzwingen,
     * dass bestimmte Widgets nur auf einem definierten Panel angezeigt werden.
     *
     * @return eine Zeichenkette, die zur ID eines Panels passen muss oder
     *         <code>null</code>. Standardwert ist <code>null</code>. 
     **/
    public String getPreferredPanelID() {
        return null;
    }
    
    /**
     * Diese Methode dient zum Verbinden dieses Widgets mit einem
     * Datensatz aus dem Dokument
     *
     * @param model ein Datensatz der Klasse <code>WidgetModel</code>
     **/
    public void setModel( WidgetModel model ) {
        if ( this.model!=null )
            this.model.deleteObserver( this );
        this.model = model;
        if ( model!=null ) {
            model.addObserver( this );
            // Naja, so ganz durchdacht ist das nun wirklich nicht:
            // nur die erste Registrierung führt zu einem Schreiben
            // der Klasse in das Model. Wenn schon ein Eintrag da ist,
            // z.B. weil schon in Datei vorhanden, wird auch nix geändert.
            // Erweiterung:
            // Lookup in WidgetFactory, ob es die Klasse dort gibt und
            // nur dann wird der Klassenname hier eingetragen. Das
            // schlieﬂt Widgets aus, die wie z.B. ConnectionLineWidget
            // nur als SubWidgets verwendet werden.
            if ( model.getClassName().length()==0 )
                model.setClassName( this );
            update( model, null );
        }
    }

    /**
     * Diese Methode dient zum Verbinden dieses Widgets mit einem
     * Datensatz aus dem Dokument. Im Gegensatz zu
     * <code>setModel()</code> wird hier jedoch keine
     * Eigentumsverhältnis ausgedrückt, d.h. der Klasseneintrag im
     * Model wird nicht verändert.
     *
     * @param model ein Datensatz der Klasse <code>WidgetModel</code>
     **/
    public void attachModel( WidgetModel model ) {
        if ( this.model!=null )
            this.model.deleteObserver( this );
        this.model = model;
        if ( model!=null ) {
            model.addObserver( this );
            update( model, null );
        }
    }

    /**
     * Liefert das mit diesem Widget verbundene Datenobjekt des
     * Dokuments
     *
     * @return ein Datensatz der Klasse <code>WidgetModel</code>
     **/
    public WidgetModel getModel() {
        return model;
    }

    /**
     * Liefert ein WidgetModel aus dem Dokument
     *
     * @return ein Datensatz der Klasse <code>WidgetModel</code>
     **/
    public WidgetModel getModel( String name ) {
        try {
            return (WidgetModel)getDocument().get( name );
        } catch ( Exception e ) {
            return null;
        }
    }

    /**
     * Liefert das Dokument in dem dieses Widget enthalten ist
     *
     * @return ein Datensatz der Klasse <code>Document</code>
     **/
    public Document getDocument() {
        return model==null?null:model.getDocument();
    }

    /**
     * Liefert den Namen, unter dem dieses Widget im Document
     * eingetragen ist. Dies ist nur eine Abkürzung für
     * <code>widget.getModel().getName()</code>
     *
     * @return Name des Widgets im Document
     **/
    public String getName() {
        return getModel()==null?null:getModel().getName();
    }

    /**
     * Liefert den benutzerdefinierten Namen dieser Komponente, der
     * nicht identisch mit dem (unveränderlichen) Namen des
     * WidgetModels im Document sein muﬂ
     *
     * @return benutzerdefinierter Name des Widgets
     **/
    public String getDisplayName() {
        if ( getModel()==null )
            return displayName;
        else
            return displayName==null?getModel().getName():displayName;
    }

    /**
     * @param name benutzerdefinierter Name des Widgets
     * @see #getDisplayName()
     **/
    public void setDisplayName( String name ) {
        if ( getModel()!=null ) {
            if ( displayName.equals( getModel().getName() ) )
                displayName = null;
            else
                displayName = name;
        }
    }

    /**
     * Mit dieser Methode läﬂt sich bestimmen, auf welchem Panel
     * dieses Widget eingefügt wurde. Dieses Panel ist auch die Parent
     * Component des Widgets
     *
     * @return das <code>WidgetPanel</code>, zu dem dieses Widget
     *         gehört (kann auch null sein, wenn das Widget noch nicht
     *         ein ein WidgetPanel eingefügt wurde)
     **/
    public WidgetPanel getPanel() {
        return panel;
    }

    /**
     * Das WidgetPanel in das das Widget eingefügt wurde, gehört
     * seinerseits zu einer View, deren Referenz sich mit dieser
     * Methode bestimmen läﬂt
     *
     * @return die <code>View</code>, zu der das WidgetPanel gehört,
     *         in dem das Widget liegt. Achtung: der Rückgabewert kann
     *         auch null sein, wenn das Widget noch nicht mit einem
     *         WidgetPanel verbunden wurde
     *
     * @see View
     **/
    public View getView() {
        return panel!=null?panel.getView():null;
    }

    /**
     * <em>Diese Methode sollte nur durch das WidgetPanel aufgerufen
     * werden!</em> Mit ihr wird die Assoziation zwischen WidgetPanel
     * und Widget hergestellt
     *
     * @param panel das <code>WidgetPanel</code>-Exemplar, in das das
     *        Widget eingefügt wurde
     **/
    public void setPanel( WidgetPanel panel ) {
        this.panel = panel;
    }

    protected void setColor( Color color ) {
        this.color = color;
    }

    protected Color getColor() {
        return color;
    }

    /**
     * Die <code>setup()</code>-Methode wird nach dem Einfügen des
     * Widgets auf das Panel aufgerufen. Zu diesem Zeitpunkt sind alle
     * Initialisierungen beendet und es ist möglich weitere - nach der
     * Erstellung einmalige - Schritte durchzuführen. Nach dem setup()
     * wird die update()-Methode aufgerufen
     **/
    protected void setup() {
    }

    /**
     * Die <code>tidyup()</code>-Methode wird vor dem Entfernen des
     * Widgets vom Panel aufgerufen. Zu diesem Zeitpunkt sind noch alle
     * Attribute gültig.
     **/
    protected void tidyup() {
    }

    /**
     * Die <code>update()</code>-Methode wird immer dann aufgerufen,
     * wenn sich ein Attribut im Model ändert. Vor dem erstmaligen
     * update() wird setup() aufgerufen, in dem Initialisierungen
     * vorgenommen werden können.
     **/
    protected void update( Observable o ) {
        color = model.getColor( WidgetModel.ATTR_COLOR );
        if ( !(this instanceof DesignTool) ) {
            int hidden = model.getInt( WidgetModel.ATTR_HIDDEN );
            setVisible( hidden==0 );
        }
        setLocked( model.getInt( WidgetModel.ATTR_LOCKED )!=0 );
        border = model.getInt( ATTR_BORDER, 1 );
        updateBounds( o );
    }

    /**
     * Diese Methode wird von der <code>update()</code>-Methode aufgerufen
     * um die Position und Groesse des Widgets an die Werte im Model
     * anzupassen. Standardmaessig wird die Position aus den Attributen
     * ATTR_X und ATTR_Y, die Groesse aus ATTR_WIDTH und ATTR_HEIGHT
     * bestimmt. Widgets die ihre Groesse anders bestimmen muessen diese
     * Methode ueberschreiben!
     **/
    protected void updateBounds( Observable o ) {
        setBounds( model.getInt( WidgetModel.ATTR_X ),
                   model.getInt( WidgetModel.ATTR_Y ),
                   model.getInt( WidgetModel.ATTR_WIDTH ),
                   model.getInt( WidgetModel.ATTR_HEIGHT ) );
    }        
    
    public PropertyDialogSheet getColorDialogSheet( PropertyDialog pd ) {
        return new FarbSheet( pd, LT( "Color" ) );
    }

    public PropertyDialog createPropertyDialog() {
        Model model = getModel();
        PropertyDialog pd = new PropertyDialog( model );
        PropertyDialogSheet s = getColorDialogSheet( pd );
        pd.addSheet( s );
        return pd;
    }

    public boolean hasPropertyDialog() {
        // return createPropertyDialog()!=null;
        return true;
    }

    /**
     * Liefert ein Kontextmenü, das zur Manipulation von Widgets
     * geeignete Funktionen enthält. Abgeleitete Widget-Klassen können
     * diese Methode überschreiben um neue Funktionen an das
     * Standardmenü anzufügen
     *
     * @return ein <code>ContextMenu</code>-Exemplar
     * @see ContextMenu
     * @see ContextMenu#add(String,String)
     * @see ContextSubmenu
     * @see View
     **/
    public ContextMenu getContextMenu() {
        ContextMenu m =  new ContextMenu( this );
        appendPropertyMenuEntry( m );
        ContextSubmenu sm = new ContextSubmenu( m, LT( "Copy&Paste" ) );
        sm.add( LT( "Copy" ), new UnhandledAction( "copy" ) );
        sm.setMnemonic( KeyEvent.VK_COPY );
        sm.add( LT( "Cut" ), new CutAction() );
        sm.setMnemonic( KeyEvent.VK_CUT );
        sm.add( LT( "Duplicate" ), new DuplicateAction() );
        sm.setMnemonic( KeyEvent.VK_PASTE );
        sm.add( LT( "Delete" ), new DeleteWidgetAction() );
        sm.setMnemonic( KeyEvent.VK_DELETE );
        m.add( sm );
        sm = new ContextSubmenu( m, LT( "Z-Order" ) );
        sm.add( LT( "to foreground" ),
                new ZOrderAction( ZOrderAction.MOVE_TO_FRONT ) );
        sm.add( LT( "to background" ),
                new ZOrderAction( ZOrderAction.MOVE_TO_BACK ) );
        m.add( sm );
//        m.add( LT( "Color..." ), getChangeColorAction() );

        // Die Gruppenzugehoerigkeit wird nun im WidgetControlCenter vorgenommen!
        //JMenu groups = getGroupsSubMenu();
        //if ( groups!=null )
        //    m.add( groups );

        return m;
    }

    protected void appendPropertyMenuEntry( ContextMenu menu ) {
        if ( hasPropertyDialog() ) {
            menu.add( LT( "Properties..." ), new PropertyDialogProxy( this ) );
            menu.addSeparator();
        }
    }
    
    public AbstractDialog getPropertyDialog( WidgetModel model ) {
        return null;
    }

    public ActionStrategy createPropertyDlgEntry( WidgetModel model ) {
        return new PropertyDialogAction( model );
    }

    public JMenu getGroupsSubMenu() {
        if ( groupsMenu==null )
            groupsMenu = new GroupSubmenu( getDocument(), LT( "Group" ) );
        return groupsMenu.getMenu( getModel() );
    }

    /**
     * Mit dieser Methode läﬂt sich ein Widget in den Vordergrund
     * schieben
     **/
    public void moveToFront() {
        if ( panel!=null )
            panel.moveToFront( this );
    }

    /**
     * Mit dieser Methode läﬂt sich ein Widget in den Hintergrund
     * schieben
     **/
    public void moveToBack() {
        if ( panel!=null )
            panel.moveToBack( this );
    }

    /**
     * stellt fest, ob das Widget das oberste in der Z-Richtung ist
     * oder nicht
     **/
    public boolean isOnTop() {
        if ( panel!=null )
            return panel.isOnTop( this );
        else
            return false;
    }

    /**
     * Entfernt das Widget vom WidgetPanel
     **/
    public void remove() {
        if ( panel!=null )
            panel.removeWidget( this );
    }

    /**
     * Die Methode <code>update()</code> ist der Dreh- und Angelpunkt
     * des MVC-Ansatzes: ändern sich die Daten des WidgetModel im
     * Dokument wird diese update()-Methode aufgerufen. Das Widget ist
     * die visuelle Repräsentation dieser Daten und daher werden in
     * der update()-Methode die Daten des WidgetModel in die interne
     * Repräsentation des Widget übersetzt. In dieser Basisklasse sind
     * dies nur die Daten von Position, Gröﬂe, Farbe und die
     * Transformationszustände. Abgeleitete Widget-Klassen, die
     * darüber hinausgehende Attribute besitzen, müssen die
     * update(Observable)-Methode überschreiben, <b>NICHT</b> diese hier.
     *
     * @param o das <code>Observable</code>-Exemplar (i.A. das zum
     *        Widget gehörende WidgetModel), das diese
     *        update()-Methode aufruft
     *
     * @param arg ein <code>Object</code>-Exemplar, das optionale
     *        Argumente enthält, die von dispatchUpdateEvents()
     *        verarbeitet werden.
     *
     * @see #update(Observable)
     * @see Observer
     **/
    public void update( Observable o, Object arg ) {
        Rectangle rect = getBounds();
        dispatchUpdateEvents( o, arg );
        addDirtyRegion( rect );
    }

    protected void addDirtyRegion( Rectangle rect ) {
        if ( getPanel()!=null ) {
            RepaintManager rm = RepaintManager.currentManager( getPanel() );
            rm.addDirtyRegion( getPanel(),
                               (int)rect.getX(), (int)rect.getY(),
                               (int)rect.getWidth(), (int)rect.getHeight() );
        }
    }

    /**
     * Wird von update() aufgerufen und behandelt das zweite Argument
     * von update()
     *
     * @param o das <code>Observable</code>-Exemplar, das die
     *        update()-Methode aufgerufen hat
     *
     * @param arg ein <code>Object</code>-Exemplar, das den Grund des
     *        Updates enthält:
     *        <ul>
     *          <li>WidgetPanel.ADD_EVENT wenn das Widget neu hinzugefügt
     *              wurde. In diesem Fall wird die setup()-Methode
     *              aufgerufen.
     *          <li>WidgetPanel.REMOVE_EVENT wenn das Widget neu hinzugefügt
     *              wurde. In diesem Fall wird die tidyup()-Methode
     *              aufgerufen.
     *        </ul>
     **/
    protected void dispatchUpdateEvents( Observable o, Object arg ) {
        if ( arg!=null ) {
            if ( arg==WidgetPanel.ADD_EVENT ) {
                setup();
                update( o );
            } else if ( arg==WidgetPanel.REMOVE_EVENT ) {
                update( o );
                tidyup();
            } else
                update( o );
        } else
            update( o );
    }

    /**
     * Erzeugt ein neues Exemplar der gleichen Widget-Klasse
     *
     * @return ein neues Widget-Exemplar
     **/
    public Object clone() {
        Class cls = getClass();
        try {
            return cls.newInstance();
        } catch ( Exception e ) {
            EventLog.out.put( EventLog.ERROR, this,
                              "Couldn't create instance of class '"
                              +cls.getName()+"'" );
            return this; // jetzt ist sowieso alles zu spät...
        }
    }

    /**
     * Der Rueckgabewert dieser Methode bestimmt, ob ein Widget in der
     * Groesse veraenderbar ist oder nicht. Von Widgets mit fixer Groesse
     * muss diese Methode daher ueberschrieben werden, da nur in diesem
     * Fall der richtige WidgetModifier verwendet wird.
     *
     * @return <code>true</code> wenn das Widget durch einen
     *         WidgetModifier in der Groesse veraendert werden darf
     **/
    public boolean isResizeable() {
        return true;
    }

    public ControlStrategy getControl() {
        return new WidgetControl();
    }

    public ActionStrategy getChangeColorAction() {
        return new ChangeColorAction();
    }

    /**
     * Diese Methode wird von paint() aufgerufen, nachdem die
     * Transformationsmatrix entsprechend gesetzt wurde, die Ausgabe
     * also im transformierten Paint-Koordinatensystem stattfindet.
     **/
    protected void paintWidget( Graphics g ) {
        super.paint( g );
    }

    protected void paintBackground( Graphics g ) {
        g.setColor( color );
        g.fillRect( 0, 0, getWidth()-1, getHeight()-1 );
    }

    /**
     *  Der Rückgabewert dieser Methode ist der Eigenschaftsdialog des
     *  Widgets, wenn für diese Widget ein spezieller PropertyDialog
     *  existiert
     **/
    public AbstractDialog getPropertyDialog() {
        return null;
    }

    /**
     *  paint-Funktion
     **/
    private int paintCount = 0;

    public void paint( Graphics g ) {
//          System.out.println( "paint["+ ++paintCount + "]: "
//                              +getClass().getName() );
        paintBackground( g );
        paintWidget( g );
    }

    // ---- Debug-Funktionen ----

    private int repaintCount = 0;

    public void repaint() {
//          System.out.println( "repaint["+ ++repaintCount + "]: "
//                              +getClass().getName() );
//          if ( repaintCount % 10 == 0 )
            super.repaint();
    }

    // --------------------------

    /**
     * Initialisiert ein leeres Model, das noch nicht im Document eingefügt
     * wurde.
     *
     * @param wm das WidgetModel, das initialisiert werden soll
     * @param pos die linke obere Ecke des Bereiches, den das Widget belegen
     *        soll
     * @param size die Ausdehnung des Widgets
     **/
    public void initializeModel( WidgetModel wm,
                                 Point pos, Dimension size ) {
        wm.setInt( WidgetModel.ATTR_ZORDER, 0 );
        wm.setInt( WidgetModel.ATTR_X, pos.x );
        wm.setInt( WidgetModel.ATTR_Y, pos.y );
        if ( size==null )
            size = getPreferredSize( 0 );
        wm.setInt( WidgetModel.ATTR_WIDTH,
                   size==null?50:(int)size.getWidth() );
        wm.setInt( WidgetModel.ATTR_HEIGHT,
                   size==null?50:(int)size.getHeight() );
        Color color = getPreferredColor();
        wm.setColor( WidgetModel.ATTR_COLOR, color==null?Color.blue:color );
    }

    // ----------------------------------------------------------------

    /**
     * Diese Methode erzeugt eine PASCL-Skriptzeile, mittels der die
     * Eigenschaften (Farbe, Ort, etc.) des Widgets zur Laufzeit
     * verändert werden.
     * Die Festlegung dieser Veränderungen wird vom Benutzer zur
     * Entwurfszeit in den Dialogen vorgenommen und steht im
     * model.
     * Da die Skriptgenerierung evtl. von einem Prototyp vorgenommen
     * werden soll, muss das model des entsprechenden Widgets übergeben
     * werden.
     **/
    public String getScript( WidgetModel wm ) {
        if ( wm==null )
            return null;
        String s, script = "";
        s = getColorScript( wm );
        if ( s!=null )
            script += s+"\n";
        s = getBoundsScript( wm );
        if ( s!=null )
            script += s+"\n";
        s = getFunctionScript( wm );
        if ( s!=null )
            script += s;
        return script.length()==0?null:script;
    }

    /**
     * siehe getScript(). Diese Methode liefert Skriptkommandos, die vor
     * Ausführung der Modellbildungsschleife gestartet werden sollen.
     *
     * @see #getScript()
     **/
    public String getSetupScript( WidgetModel wm ) {
        return null;
    }

    /**
     * siehe getScript(). Diese Methode liefert Skriptkommandos, die nach
     * Ausführung der Modellbildungsschleife gestartet werden sollen.
     *
     * @see #getScript()
     **/
    public String getTidyupScript( WidgetModel wm ) {
        return null;
    }

    /**
     * Generiert Source, der im Bereich der Unterprogramme in das
     * Gesamtskript eingesetzt wird.
     **/
    public void getSubScript( WidgetModel wm, IndentedTextWriter writer )  {
    }
    
    /**
     * Generiert den PASCL-Befehl zur Farbgebung.
     * Wird in den einzelnen Widgetklassen überschrieben.
     **/
    protected String getColorScript( WidgetModel wm ) {
        return null;
    }

    /**
     * Generiert den PASCL-Befehl zur Positionierung des Objekts.
     * Wird in den einzelnen Widgetklassen überschrieben.
     **/
    protected String getBoundsScript( WidgetModel wm )  {
        return null;
    }

    /**
     * Generiert eien Widget-spezifischen PASCL-Befehl (zB. Funktion eines
     * Graphen). Wird in den einzelnen Widgetklassen überschrieben.
     **/
    protected String getFunctionScript( WidgetModel wm )  {
        return null;
    }

    protected static class PropertyAction extends ActionStrategy {
        protected PropertyDialog dlg;

        public PropertyAction( PropertyDialog dlg ) {
            this.dlg = dlg;
        }

        public void actionPerformed( ActionEvent e ) {
            if ( dlg!=null )
                dlg.show();
        }
    }
    
    protected static class PropertyDialogAction extends ActionStrategy {
        protected WidgetModel model;
        protected JDialog dlg = null;

        public PropertyDialogAction( WidgetModel model ) {
            this.model = model;
        }

        public void actionPerformed( ActionEvent e ) {
            if ( dlg==null ) {
                if ( model==null )
                    return;
                Widget w = WidgetFactory.getPrototype( model );
                if ( w!=null )
                    dlg = w.getPropertyDialog( model );
            }
            if ( dlg!=null )
                dlg.show();
        }
    }

    public boolean isRequestFocusEnabled() {
        return isDesignMode();
    }

    public void keyPressed( KeyEvent e ) {
        Command cmd = null;
        View view = getPanel().getView();

        switch ( e.getKeyCode() ) {
        case KeyEvent.VK_DELETE:
        case KeyEvent.VK_BACK_SPACE:
            cmd = new CutWidgetCommand( view, getModel() );
            break;
        case KeyEvent.VK_SPACE:
            PASCLInterpreter i = (PASCLInterpreter)Application.getAttribute( "interpreter" );
            if ( i!=null ) {
                if ( i.isPaused() )
                    i.resume();
                else
                    i.pause();
            }
            break;
        case KeyEvent.VK_LEFT:
        case KeyEvent.VK_KP_LEFT:
            cmd = keyboardMove( -1, 0, e.isShiftDown() );
            break;
        case KeyEvent.VK_RIGHT:
        case KeyEvent.VK_KP_RIGHT:
            cmd = keyboardMove( 1, 0, e.isShiftDown() );
            break;
        case KeyEvent.VK_UP:
        case KeyEvent.VK_KP_UP:
            cmd = keyboardMove( 0, -1, e.isShiftDown() );
            break;
        case KeyEvent.VK_DOWN:
        case KeyEvent.VK_KP_DOWN:
            cmd = keyboardMove( 0, 1, e.isShiftDown() );
            break;
        }
        if ( cmd!=null )
            view.getCommandProcessor().execute( cmd );
    }

    public void keyReleased( KeyEvent e ) {
    }

    public void keyTyped( KeyEvent e ) {
    }

    protected Command keyboardMove( int dx, int dy, boolean speedup ) {
        if ( speedup ) {
            dx *= 10;
            dy *= 10;
        }
        dx += getModel().getInt( WidgetModel.ATTR_X );
        dy += getModel().getInt( WidgetModel.ATTR_Y );
        return getMoveCommand( getModel(), dx, dy );
    }
}
