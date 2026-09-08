package de.uniwuerzburg.physik.pakma.gui.widget.plotter3d;

/**
 * Diese Klasse repr�sentiert einen Punkt im dreidimensionalen Raum mit homogenen Koordinaten
 * @author Bernhard Gr&ouml;hling
 */
public class Point3D implements java.lang.Cloneable
{
  private double x, y, z, w;

/**
 * Konstruktor f�r ein Point3D-Objekt
 * @param x X-Koordinate
 * @param y Y-Koordinate
 * @param z Z-Koordinate
 */
  public Point3D (double x, double y, double z, double w)
  {
    this.x = x;
    this.y = y;
    this.z = z;
    this.w = w;
  }

  public Point3D (double x, double y, double z)
  {
    this.x = x;
    this.y = y;
    this.z = z;
    this.w = 1;
  }

/**
 * Konstruktor f�r eine "tiefe" Kopie eines Point3D-Objekts
 * @param point zu kopierender Originalpunkt
 */
  public Point3D (Point3D point)
  {
    this.x = point.getX();
    this.y = point.getY();
    this.z = point.getZ();
		this.w = point.getW();
  }

/**
 * Zugriffsmethode f�r die X-Koordinate des Punktes
 * @return x X-Koordinate
 */
  public double getX()
  {
    return this.x;
  }

/**
 * Zugriffsmethode f�r die Y-Koordinate des Punktes
 * @return y Y-Koordinate
 */
  public double getY()
  {
    return this.y;
  }

/**
 * Zugriffsmethode f�r die Z-Koordinate des Punktes
 * @return z Z-Koordinate
 */
  public double getZ()
  {
    return this.z;
  }


	public double getW()
	{
		return this.w;
	}
	
/**
 * Methode zum Setzen aller Koordinaten
 * @param x Neue X-Koordinate des Punktes
 * @param y Neue Y-Koordinate des Punktes
 * @param z Neue Z-Koordinate des Punktes
 */
  public void set (double x, double y, double z)
  {
    this.x = x;
    this.y = y;
    this.z = z;
  }

/**
 * Methode zum Setzen der X-Koordinate
 * @param x Neue X-Koordinate des Punktes
 */
  public void setX (double x)
  {
    this.x = x;
  }

/**
 * Methode zum Setzen der Y-Koordinate
 * @param y Neue Y-Koordinate des Punktes
 */
  public void setY (double y)
  {
    this.y = y;
  }

/**
 * Methode zum setzen der Z-Koordinate
 * @param z Neue Z-Koordinate des Punktes
 */
  public void setZ (double z)
  {
    this.z = z;
  }



  public void setW (double w)
  {
    this.w = w;
  }

  public static float skalarMul(Point3D p1, Point3D p2)
  {
    double res = (p1.getX()*p2.getX()) + (p1.getY()*p2.getY()) + (p1.getZ()*p2.getZ());
    return (float) res;
  }

  public void norm()
  {
    double betrag = Math.sqrt(x*x + y*y + z*z);
    this.x = x / betrag;
    this.y = y / betrag;
    this.z = z / betrag;

  }
}
