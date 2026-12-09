// Independent rational finite-example check for AGPM/Moser R02.
// This program intentionally does not read/call the Python checker.
#include <boost/multiprecision/cpp_int.hpp>
#include <boost/rational.hpp>
#include <array>
#include <vector>
#include <iostream>
using boost::multiprecision::cpp_int;
using R = boost::rational<cpp_int>;
using Point = std::array<R,2>;
R absr(R v) {return v < 0 ? -v : v;}
R triangle(const Point& a, const Point& b, const Point& c) {
  return absr((b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]))/R(2);
}
int main(){
 const Point a{R(0),R(0)},b{R(1,2),R(0)},c{R(1,2),R(1,2)};
 const Point s0{R(-1,2),R(0)};
 if(triangle(a,b,c)!=R(1,8))return 2;
 if(triangle(s0,b,c)!=R(1,4))return 3;
 // Triangle anchor area implies both coordinate bounds for arbitrary P.
 std::vector<Point> v={Point{R(3),R(7)},Point{R(17,11),R(-19,7)},Point{R(-2,9),R(7,3)}};
 for(const auto& p:v){
   R from_bottom=triangle(a,b,p), from_side=triangle(b,c,p);
   if(from_bottom!=absr(p[1])/R(4))return 4;
   if(from_side!=absr(p[0]-R(1,2))/R(4))return 5;
 }
 const R scale(3,2);
 if(triangle(Point{scale*a[0],scale*a[1]},Point{scale*b[0],scale*b[1]},Point{scale*c[0],scale*c[1]})!=scale*scale*R(1,8))return 6;
 std::cout<<"C++17 independently checked: anchor area=1/8, joint example=1/4,"
          <<" exact horizontal/vertical anchor bounds and scale-square law\n";
 return 0;
}
