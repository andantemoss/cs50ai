n = 10
p = 0.3
q = 0.4 
from math import comb

sum = 0
for i in range(n):
    sum = sum + comb(2*n - 1, n)*(p**n)*((1-p)**(n-1))

print(sum)